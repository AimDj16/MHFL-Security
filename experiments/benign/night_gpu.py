"""Windows WDDM preflight. No process termination or GPU allocation."""
import re
import subprocess
import sys

ROW = re.compile(r"^\s*\|\s*\d+\s+(?:N/A|\d+)\s+(?:N/A|\d+)\s+(\d+)\s+(\S+)\s+(.+?)\s*\|\s*$")
COMPUTE = re.compile(r"(?:pythonw?(?:3(?:\.\d+)?)?|julia|matlab|octave|rscript|ollama|llama-server|blender|cuda[^\s]*)\.exe",re.I)


def inspect_table(output, python_pids=()):
    if 'Processes:' not in output:
        raise ValueError('NVIDIA process table unavailable')
    table = output.split('Processes:',1)[1]
    if 'No running processes found' in table:
        return [], []
    blocked, desktop = [], []
    for line in table.splitlines():
        if not re.match(r'^\s*\|\s*\d',line):
            continue
        match = ROW.match(line)
        if not match:
            raise ValueError('Unrecognised NVIDIA process row: '+line)
        pid,kind,description = match.groups()
        item = f'PID {pid} type {kind} {description}'
        if kind not in ('C+G','G') or pid in python_pids or COMPUTE.search(description):
            blocked.append(item)
        else:
            desktop.append(item)
    if not blocked and not desktop and not ('PID' in table and 'Type' in table and '====' in table):
        raise ValueError('Incomplete NVIDIA process information')
    return blocked, desktop


def main():
    proc = subprocess.run(['nvidia-smi'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          text=True,errors='replace',timeout=30)
    if proc.returncode:
        print('NVIDIA status query failed',proc.returncode,proc.stdout)
        return 2
    try:
        blocked, desktop = inspect_table(proc.stdout,set(sys.argv[1:]))
    except ValueError as exc:
        print(proc.stdout,exc)
        return 2
    print('Graphics and mixed graphics contexts:',len(desktop))
    for item in desktop:
        print('  ',item)
    if blocked:
        for item in blocked:
            print('CHECK active GPU process:',item)
        return 3
    print('PASS no dedicated compute process or recognised GPU training worker')
    return 0


if __name__=='__main__':
    sys.exit(main())
