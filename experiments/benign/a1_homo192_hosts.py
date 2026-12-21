"""A1 100% HOMO wave on the reassigned workstations (see docs/methodology/A1_IMAGE_REASSIGNMENT_v1.json).

Runs the frozen worker unchanged. Only the registration file and the host check are replaced.
"""
import json
from pathlib import Path

import a1_homo192 as a1

REASSIGNED = Path(__file__).resolve().parents[2] / 'docs/methodology/A1_IMAGE_REASSIGNMENT_v1.json'
HOSTS = {'PC01': 'STU-CZC6237384', 'PC03': 'STU-CZC623738S', 'PC04': 'STU-CZC623738T',
         'PC07': 'STU-CZC623738R', 'PC09': 'STU-CZC623738N', 'PC10': 'STU-CZC6237385'}


def slots(registration):
    """The frozen design checks of a1_homo192.slots, with the six reassigned hosts."""
    original = json.loads(a1.REGISTRY.read_text(encoding='utf8'))
    design = [k for k in original if k not in ('slots', 'status', 'host_reassignment')]
    if any(registration.get(k) != original[k] for k in design):
        raise ValueError('The reassignment changes the A1 design')
    planned = registration['slots']
    if (set(planned) != set(HOSTS) or {k: v['hostname'] for k, v in planned.items()} != HOSTS or
            {(v['dataset'], v['width']) for v in planned.values()} !=
            {(d, w) for d in ('cifar10', 'fashion-mnist') for w in (4, 8, 16)}):
        raise ValueError('Incomplete six-host A1 plan')
    return planned


def main():
    a1.slots = slots
    a1.REGISTRY = REASSIGNED
    a1.main()


if __name__ == '__main__':
    main()
