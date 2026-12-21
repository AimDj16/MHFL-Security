"""Large-capacity FedAvg clean references that keep per-client update records.

The frozen E6.0-A and E6.0-B Large references did not save per-client update sizes, so the
fixed Gaussian sigma cannot be calibrated against Large clients. This module runs the
unchanged night192.py worker for width 16 (Large) on the two registered hosts that already
run the homogeneous FedAvg references:

    PC05  HOMO  FedAvg  Large  (CIFAR-10 and Fashion-MNIST, seeds 42 and 211)
    PC06  HS    FedAvg  Large  (same four trajectories)

The allocation and mechanism are those of the registered Small and Medium reference jobs on
PC01 (HOMO) and PC03 (HS). Only the workstations differ.

Nothing in night192.py is edited. Only its job table, host table and prior-archive table are
replaced in memory before main() runs, so every check in the worker still applies. The prior
archive check is dropped because results go to a separate folder.
"""
import night192 as base

LARGE_JOBS = {
    'PC05': ('7Z', 'LARGE-HOMO', 'HOMO', 'FedAvg', (16,)),
    'PC06': ('88', 'LARGE-HS', 'HS', 'FedAvg', (16,)),
}
# The registered Small and Medium job each Large job must match in allocation and mechanism.
REFERENCE = {'PC05': 'PC01', 'PC06': 'PC03'}


def configure(module=base):
    """Swap the worker's tables. Refuse unless each host is registered under that suffix and each
    allocation and mechanism match the registered Small and Medium job, so Large is comparable."""
    for pc, job in LARGE_JOBS.items():
        reference = module.JOBS[REFERENCE[pc]]
        if (reference[2], reference[3]) != (job[2], job[3]) or reference[4] != (4, 8):
            raise RuntimeError('Large job does not match the registered reference job for ' + pc)
        if module.JOBS[pc][0] != job[0]:
            raise RuntimeError('Host suffix for ' + pc + ' is not the registered one')
    module.JOBS = dict(LARGE_JOBS)
    module.HOSTS = {'STU-CZC62373' + job[0]: pc for pc, job in LARGE_JOBS.items()}
    module.PREVIOUS = {}
    return module


def main():
    configure()
    base.main()


if __name__ == '__main__':
    main()
