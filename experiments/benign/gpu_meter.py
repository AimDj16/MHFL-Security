"""Whole-device NVIDIA readings. Power includes background workloads."""
import math
import subprocess
import threading
import time
from contextlib import contextmanager
from datetime import datetime,timezone


def read():
    cmd = ["nvidia-smi","-i","0","--query-gpu=power.draw,utilization.gpu,memory.used,temperature.gpu",
           "--format=csv,noheader,nounits"]
    line = subprocess.check_output(cmd,text=True,timeout=5,stderr=subprocess.STDOUT)
    def number(s):
        try:
            x = float(s)
            return x if math.isfinite(x) and x>=0 else None
        except ValueError:
            return None
    return dict(zip(("watts","util_percent","memory_MiB","temp_C"),
                    map(number,line.strip().split(",")),strict=True))


def summary(samples):
    out = {}
    for key in ("watts","util_percent","memory_MiB","temp_C"):
        values = [s[key] for s in samples if s[key] is not None]
        if values:
            out[key] = dict(mean=sum(values)/len(values),peak=max(values))
    pairs = [(b["s"]-a["s"],(a["watts"]+b["watts"])/2)
             for a,b in zip(samples,samples[1:])
             if None not in (a["watts"],b["watts"]) and 0<b["s"]-a["s"]<=3]
    out["power_coverage_s"] = sum(dt for dt,w in pairs)
    out["estimated_Wh"] = sum(dt*w for dt,w in pairs)/3600 if pairs else None
    return out


@contextmanager
def monitor(folder,phase,save):
    folder.mkdir(exist_ok=True)
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = folder/f"gpu-{phase}-{tag}.json"
    stop = threading.Event()
    samples = []
    errors = []
    start = time.perf_counter()
    def poll():
        while not stop.is_set():
            try:
                row = read()
                row["s"] = time.perf_counter()-start
                samples.append(row)
                if len(samples)==1:
                    print("GPU 0",row,flush=True)
            except (OSError,subprocess.SubprocessError,ValueError) as exc:
                if not errors:
                    print("Telemetry unavailable:",exc,flush=True)
                errors[:] = [str(exc)]
            if stop.wait(.75):
                break
    thread = threading.Thread(target=poll,daemon=True)
    thread.start()
    try:
        yield
    finally:
        elapsed = time.perf_counter()-start
        stop.set()
        thread.join()
        rows = [s for s in samples if s["s"]<=elapsed]
        report = summary(rows)
        save(path,dict(start_utc=tag,phase=phase,wall_s=elapsed,device_index=0,
                       samples=rows,errors=errors,summary=report))
        print("GPU session",phase,elapsed,report,flush=True)
