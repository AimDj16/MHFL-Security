"""Large-capacity FedAvg clean references that keep per-client update records.

The frozen E6.0-A and E6.0-B Large references did not save per-client update sizes, so the
fixed Gaussian sigma cannot be calibrated against Large clients. This module runs the
unchanged night192.py worker for width 16 (Large) on the two registered hosts that already
run the homogeneous FedAvg references:

    PC01  HOMO  FedAvg  Large  (CIFAR-10 and Fashion-MNIST, seeds 42 and 211)
    PC03  HS    FedAvg  Large  (same four trajectories)

Nothing in night192.py is edited. Only its job table, host table and prior-archive table are
replaced in memory before main() runs, so every check in the worker still applies. The prior
archive check is dropped because results go to a separate folder.
"""
import night192 as base

LARGE_JOBS = {
    'PC01': ('84', 'LARGE-HOMO', 'HOMO', 'FedAvg', (16,)),
    'PC03': ('8S', 'LARGE-HS', 'HS', 'FedAvg', (16,)),
}


def configure(module=base):
    """Swap the worker's tables. Refuse unless each host, allocation and mechanism match the
    registered Small and Medium reference jobs, so Large is comparable with them."""
    for pc, job in LARGE_JOBS.items():
        small = module.JOBS[pc]
        if (small[0], small[2], small[3]) != (job[0], job[2], job[3]) or small[4] != (4, 8):
            raise RuntimeError('Large job does not match the registered reference job for ' + pc)
    module.JOBS = dict(LARGE_JOBS)
    module.HOSTS = {'STU-CZC62373' + job[0]: pc for pc, job in LARGE_JOBS.items()}
    module.PREVIOUS = {}
    return module


def main():
    configure()
    base.main()


if __name__ == '__main__':
    main()
