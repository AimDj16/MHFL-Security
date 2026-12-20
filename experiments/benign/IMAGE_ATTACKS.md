# Image A1, A2 and A3 intervention interface

This opt-in interface implements the three representatives in
[`IMG-192 v1.0`](../../docs/methodology/IMAGE192_POLICY.md) for the existing
ResNet-20 image worker. It does not launch a study or change the clean queue.
The historical `vision_a1.py` uses an older naming convention for a targeted
MLP example; the frozen image policy uses A1 for random flipping and A2 for
targeted flipping.

Import `ImageAttack` from `image_attacks.py` in `experiments/benign`. Construct
it after loading the qualified allocation, using the training row owner array,
the 30-client `matching_strata` array, training labels and experiment seed:

```python
attack = ImageAttack(config, mark['owner'], mark['matching_strata'], y, seed)
history = night192.trajectory(case, seed, data, mark, widths, groups, env,
                              attack=attack)
```

Use a fresh case directory for each representative and proportion. The worker
stores `attack.json` and binds the attack manifest into every checkpoint's
resume context. The existing host-locked clean launcher does not accept attack
arguments. A separate approved launcher can call this interface after checking
dataset, registration, output location and runtime prerequisites.

Configuration examples, with **illustrative values only**:

```json
{"kind":"A1","percent":10,"fraction":0.5}
{"kind":"A2","percent":10,"fraction":0.5,"source":2,"target":7}
{"kind":"A3","percent":10,"mode":"additive","sigma":0.01}
```

Register actual fractions, the ordered A2 class event for each dataset, and
the A3 Gaussian standard deviation in a versioned study record before running
comparisons. These examples are not study settings. A3's `sigma` is an absolute
per-coordinate standard deviation in the native trainable tensor units; it is
not automatically scaled to an update norm. The injected object is the local
model submission after ordinary training and before native aggregation.

The [A1 registration](../../docs/methodology/A1_IMAGE_REGISTRATION.md) fixes
the fraction at 100% for CIFAR-10 and Fashion-MNIST. The earlier
[qualification proposal](A1_QUALIFICATION.md) is superseded for the primary
study. The first six-computer HOMO wave has its own launcher.

Within each seed, affected clients are nested at 3, 6 and 9, selecting 1, 2
and 3 from each ten-client stratum. Selection is independent of labels and
development results. A1 chooses a registered fraction of all training rows of
each affected client and assigns a fixed, uniformly chosen *incorrect* class
per chosen row. A2 chooses that fraction among source-class rows and changes
only those labels to the registered target. Rows are chosen once and used for
all exposure rounds. A client with zero source support stays assigned and has
zero affected rows. Natural client sample weights do not change.

Zero-based training steps 0–95 receive the intervention; steps 96–191 resume
clean labels or submissions from the paired trajectory's current state. The
worker retains natural update diagnostics for A3 and adds `submitted_l2` to
each client row. The manifest records affected client IDs, owner fingerprint,
and affected-position counts and digests. Keep the qualified allocation and
class registration with the run to interpret those digests.

Run the synthetic checks from this directory with
`python -m unittest -v test_image_attacks`. Full worker tests require the
project's pinned PyTorch, FedAggHub and DataHub environment. No training or
reserved test data are needed for the synthetic checks.
