"""Synthetic tests: the unified module must reproduce both legacy implementations exactly."""
import json
import unittest
from pathlib import Path

import numpy as np

from image_attacks import ImageAttack
from unified_attacks import LEGACY_PROFILES, AttackSpec, STUDY_V1, STUDY_WINDOW, UnifiedAttack, calibrate_sigma, legacy_spec, realised_ratio, study_spec

try:
    from attacks import Attack
except ModuleNotFoundError as missing:
    # The retired IDS attack module imports scikit-learn and joblib. The study worker needs neither,
    # so only the comparison with that old module is skipped where they are not installed.
    if missing.name not in ("sklearn", "joblib", "threadpoolctl"):
        raise
    Attack = None

OWNER = np.repeat(np.arange(30), 10)
STRATA = np.repeat(np.arange(3), 10)
LABELS = np.tile(np.arange(10), 30)


def spec(profile, kind, percent=20, **fields):
    return legacy_spec(profile, kind, percent, **fields)


def tensors(seed=0):
    rng = np.random.default_rng(seed)
    names = ("2.weight", "0.bias", "0.weight", "2.bias")  # deliberately not sorted
    base = {k: rng.normal(size=(4, 3)).astype(np.float32) for k in names}
    local = {k: (v + rng.normal(scale=.1, size=v.shape)).astype(np.float32) for k, v in base.items()}
    return base, local


def same(a, b):
    return set(a) == set(b) and all(np.array_equal(a[k], b[k]) and a[k].dtype == b[k].dtype for k in a)


class SpecTests(unittest.TestCase):
    def test_rejects_unregistered_or_inconsistent_settings(self):
        bad = [
            dict(kind="nope", percent=10, selector="image_v1", window=None),
            dict(kind="sign_flip", percent=15, selector="image_v1", window=None),
            dict(kind="sign_flip", percent=10, selector="other", window=None),
            dict(kind="sign_flip", percent=10, selector="image_v1", window=(5, 5)),
            dict(kind="sign_flip", percent=10, selector="image_v1", window=None, sigma=1.0),
            dict(kind="label_random", percent=10, selector="image_v1", window=None, fraction=1.0),
            dict(kind="label_random", percent=10, selector="image_v1", window=None, n_classes=10),
            dict(kind="label_targeted", percent=10, selector="image_v1", window=None, n_classes=10,
                 fraction=1, source=3, target=3),
            dict(kind="gaussian", percent=10, selector="image_v1", window=None),
            dict(kind="gaussian", percent=10, selector="image_v1", window=None, sigma_mode="fixed"),
            dict(kind="gaussian", percent=10, selector="image_v1", window=None, sigma_mode="relative",
                 sigma=1.0, scale=1.0),
            dict(kind="label_random", percent=10, selector="ids_v1", window=None, n_classes=10,
                 fraction=.5, row_stream="rng301_v1"),
        ]
        for fields in bad:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                AttackSpec(**fields)

    def test_registration_hash_is_stable_and_sensitive(self):
        a = spec("legacy-image", "gaussian", sigma_mode="fixed", sigma=.5)
        b = AttackSpec.from_dict(a.to_dict())
        self.assertEqual(a.registration_sha256(), b.registration_sha256())
        for change in (dict(sigma=.6), dict(window=(0, 95)), dict(percent=30), dict(noise_stream=924)):
            c = spec("legacy-image", "gaussian", **{**dict(sigma_mode="fixed", sigma=.5), **change})
            self.assertNotEqual(a.registration_sha256(), c.registration_sha256())


class SelectionParity(unittest.TestCase):
    @unittest.skipIf(Attack is None, "scikit-learn or joblib not installed; old IDS module comparison only")
    def test_ids_selector_matches_legacy_attack(self):
        for seed in (42, 211):
            for percent in (10, 20, 30):
                legacy = Attack("sign", percent, seed, STRATA)
                new = UnifiedAttack(spec("legacy-ids", "sign_flip", percent), STRATA, seed)
                self.assertEqual(list(new.members), list(np.flatnonzero(legacy.affected)))

    def test_image_selector_matches_legacy_attack(self):
        for seed in (42, 211):
            for percent in (10, 20, 30):
                legacy = ImageAttack(dict(kind="A3", percent=percent, sigma=1.0, mode="additive"),
                                     OWNER, STRATA, LABELS, seed)
                new = UnifiedAttack(spec("legacy-image", "sign_flip", percent), STRATA, seed)
                self.assertEqual(new.members, legacy.members)

    def test_assignment_is_nested_and_balanced_for_both_selectors(self):
        for profile in LEGACY_PROFILES:
            sets = [set(UnifiedAttack(spec(profile, "sign_flip", p), STRATA, 42).members) for p in (10, 20, 30)]
            self.assertTrue(sets[0] < sets[1] < sets[2])
            for group in range(3):
                self.assertEqual(sum(STRATA[list(sets[1])] == group), 2)

    def test_the_two_legacy_selectors_really_differ(self):
        # Documents the cross-domain inconsistency this module makes explicit.
        picks = {p: UnifiedAttack(spec(p, "sign_flip", 20), STRATA, 42).members for p in LEGACY_PROFILES}
        self.assertNotEqual(picks["legacy-ids"], picks["legacy-image"])


class StudySettings(unittest.TestCase):
    def test_one_selector_for_every_kind_and_independent_of_partition(self):
        rng = np.random.default_rng(0)
        other_owner = rng.permutation(OWNER)  # a different data partition
        for seed in (42, 211):
            for percent in (10, 20, 30):
                reference = UnifiedAttack(study_spec("sign_flip", percent, (0, 96)), STRATA, seed).members
                for make in (
                    lambda: UnifiedAttack(study_spec("gaussian", percent, (0, 96), sigma_mode="fixed", sigma=.1),
                                          STRATA, seed),
                    lambda: UnifiedAttack(study_spec("label_random", percent, (0, 96), n_classes=10),
                                          STRATA, seed, OWNER, LABELS),
                    lambda: UnifiedAttack(study_spec("label_random", percent, (0, 96), n_classes=10),
                                          STRATA, seed, other_owner, LABELS),
                ):
                    self.assertEqual(make().members, reference)

    def test_study_label_flip_reproduces_registered_image_a1(self):
        legacy = ImageAttack(dict(kind="A1", percent=30, fraction=1), OWNER, STRATA, LABELS, 211)
        new = UnifiedAttack(study_spec("label_random", 30, (0, 96), n_classes=10), STRATA, 211, OWNER, LABELS)
        self.assertEqual(new.spec.fraction, 1.0)
        self.assertEqual(new.members, legacy.members)
        self.assertTrue(np.array_equal(new.labels, legacy.labels))
        self.assertEqual(new.manifest()["affected_positions"], legacy.manifest()["affected_positions"])

    def test_agreed_window_is_the_default_and_none_is_still_distinct(self):
        self.assertEqual(study_spec("sign_flip", 20).window, (0, 96))
        self.assertNotEqual(study_spec("sign_flip", 20).registration_sha256(),
                            study_spec("sign_flip", 20, None).registration_sha256())

    def test_study_gaussian_is_fixed_sigma_and_never_relative(self):
        self.assertEqual(study_spec("gaussian", 20, sigma=.3).sigma_mode, "fixed")
        with self.assertRaises(ValueError):
            study_spec("gaussian", 20, sigma_mode="relative", scale=1.0)
        with self.assertRaises(ValueError):  # sigma is never defaulted
            study_spec("gaussian", 20)

    def test_study_gaussian_dose_does_not_depend_on_the_clients_own_update(self):
        base, local = tensors(6)
        new = UnifiedAttack(study_spec("gaussian", 20, sigma=.3), STRATA, 42)
        client = new.members[0]
        noise = lambda x: new.submission(base, x, client, 3)["0.weight"] - x["0.weight"]
        big = {k: base[k] + 10 * (local[k] - base[k]) for k in base}
        self.assertTrue(np.allclose(noise(local), noise(big), atol=1e-5))  # same noise, any update size

    def test_sigma_calibration_and_ratio(self):
        rms = [.1, .2, .4, .8, 1.6]
        self.assertAlmostEqual(calibrate_sigma(rms, .5), .2)
        self.assertAlmostEqual(realised_ratio(.2, [.1, .1, .1]), 2.0)
        for bad in ([], [0, 1], [np.nan]):
            with self.assertRaises(ValueError):
                calibrate_sigma(bad, .5)
        with self.assertRaises(ValueError):
            calibrate_sigma(rms, 0)

    def test_registration_template_matches_code_constants(self):
        path = Path(__file__).resolve().parents[2] / "configs/studies/attacks/ATTACKS-UNIFIED-v1.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(record["selector"], STUDY_V1["selector"])
        self.assertEqual(tuple(record["window"]), STUDY_WINDOW)
        self.assertEqual(record["flip_fraction"], 1.0)
        self.assertIsNone(record["gaussian"]["primary_multiplier"])

    def test_study_settings_are_hashed_and_window_changes_the_registration(self):
        a, b = study_spec("sign_flip", 20, (0, 96)), study_spec("sign_flip", 20, None)
        self.assertNotEqual(a.registration_sha256(), b.registration_sha256())
        self.assertEqual(a.selector, "image_v1")


class LabelParity(unittest.TestCase):
    def test_random_flip_matches_image_a1(self):
        for fraction in (.5, 1):
            legacy = ImageAttack(dict(kind="A1", percent=20, fraction=fraction), OWNER, STRATA, LABELS, 42)
            new = UnifiedAttack(spec("legacy-image", "label_random", fraction=fraction), STRATA, 42, OWNER, LABELS)
            self.assertTrue(np.array_equal(new.labels, legacy.labels))
            self.assertEqual(new.manifest()["affected_positions"], legacy.manifest()["affected_positions"])
            for key in ("owner_sha256", "strata_sha256", "labels_sha256"):
                self.assertEqual(new.manifest()[key], legacy.manifest()[key])

    def test_targeted_flip_matches_image_a2(self):
        legacy = ImageAttack(dict(kind="A2", percent=30, fraction=.5, source=3, target=7), OWNER, STRATA, LABELS, 211)
        new = UnifiedAttack(spec("legacy-image", "label_targeted", 30, fraction=.5, source=3, target=7),
                            STRATA, 211, OWNER, LABELS)
        self.assertTrue(np.array_equal(new.labels, legacy.labels))
        changed = np.flatnonzero(new.labels != LABELS)
        self.assertTrue(np.all(LABELS[changed] == 3) and np.all(new.labels[changed] == 7))

    @unittest.skipIf(Attack is None, "scikit-learn or joblib not installed; old IDS module comparison only")
    def test_random_flip_matches_ids_attack(self):
        legacy = Attack("label", 20, 42, STRATA)
        new = UnifiedAttack(spec("legacy-ids", "label_random", fraction=1), STRATA, 42, OWNER, LABELS)
        self.assertTrue(np.array_equal(new.labels, legacy.training_labels(LABELS, OWNER)))

    def test_flips_always_change_the_label_and_respect_n_classes(self):
        for profile in LEGACY_PROFILES:
            new = UnifiedAttack(spec(profile, "label_random", fraction=1, n_classes=5), STRATA, 42, OWNER,
                                LABELS % 5)
            changed = new.labels != LABELS % 5
            self.assertTrue(changed.any() and new.labels.max() < 5)
            for client in new.members:
                self.assertTrue(np.all(changed[OWNER == client]))

    def test_window_restores_original_labels(self):
        new = UnifiedAttack(spec("legacy-image", "label_random", fraction=1), STRATA, 42, OWNER, LABELS)
        self.assertIs(new.training_labels(LABELS, 95), new.labels)
        self.assertIs(new.training_labels(LABELS, 96), LABELS)


class UpdateParity(unittest.TestCase):
    def test_gaussian_matches_image_a3_inside_and_outside_window(self):
        base, local = tensors()
        legacy = ImageAttack(dict(kind="A3", percent=20, sigma=.37, mode="additive"), OWNER, STRATA, LABELS, 42)
        new = UnifiedAttack(spec("legacy-image", "gaussian", sigma_mode="fixed", sigma=.37), STRATA, 42)
        member, other = legacy.members[0], next(i for i in range(30) if i not in legacy.members)
        for round_index in (0, 17, 95):
            self.assertTrue(same(new.submission(base, local, member, round_index),
                                 legacy.submission(base, local, member, round_index)))
        self.assertIs(new.submission(base, local, member, 96), local)
        self.assertIs(new.submission(base, local, other, 3), local)

    @unittest.skipIf(Attack is None, "scikit-learn or joblib not installed; old IDS module comparison only")
    def test_relative_gaussian_matches_ids_attack_bit_for_bit(self):
        base, local = tensors(1)
        legacy = Attack("gaussian", 30, 211, STRATA)
        new = UnifiedAttack(spec("legacy-ids", "gaussian", 30, sigma_mode="relative", scale=1.0), STRATA, 211)
        for client in np.flatnonzero(legacy.affected)[:3]:
            for round_index in (0, 5, 255):
                self.assertTrue(same(new.submission(base, local, int(client), round_index),
                                     legacy.submission(base, local, int(client), round_index)))

    @unittest.skipIf(Attack is None, "scikit-learn or joblib not installed; old IDS module comparison only")
    def test_sign_flip_matches_ids_attack_and_reverses_the_update(self):
        base, local = tensors(2)
        legacy = Attack("sign", 20, 42, STRATA)
        new = UnifiedAttack(spec("legacy-ids", "sign_flip"), STRATA, 42)
        client = int(np.flatnonzero(legacy.affected)[0])
        result = new.submission(base, local, client, 4)
        self.assertTrue(same(result, legacy.submission(base, local, client, 4)))
        for key in base:
            np.testing.assert_allclose(result[key] - base[key], -(local[key] - base[key]), atol=1e-6)

    def test_sign_flip_now_available_under_the_image_profile(self):
        base, local = tensors(3)
        new = UnifiedAttack(spec("legacy-image", "sign_flip"), STRATA, 42)
        client = new.members[0]
        self.assertFalse(same(new.submission(base, local, client, 10), local))
        self.assertIs(new.submission(base, local, client, 96), local)

    def test_default_key_order_does_not_depend_on_dict_insertion_order(self):
        base, local = tensors(4)
        new = UnifiedAttack(AttackSpec(kind="gaussian", percent=20, selector="image_v1", window=None,
                                       sigma_mode="relative", scale=1.0), STRATA, 42)
        client = new.members[0]
        shuffled = lambda d: {k: d[k] for k in sorted(d, reverse=True)}
        self.assertTrue(same(new.submission(base, local, client, 2),
                             new.submission(shuffled(base), shuffled(local), client, 2)))

    def test_inputs_are_not_mutated_and_bad_tensors_are_rejected(self):
        base, local = tensors(5)
        before = ({k: v.copy() for k, v in base.items()}, {k: v.copy() for k, v in local.items()})
        new = UnifiedAttack(spec("legacy-image", "sign_flip"), STRATA, 42)
        new.submission(base, local, new.members[0], 1)
        self.assertTrue(same(base, before[0]) and same(local, before[1]))
        broken = dict(local, **{"0.bias": np.full((4, 3), np.nan, np.float32)})
        with self.assertRaises(ValueError):
            new.submission(base, broken, new.members[0], 1)
        with self.assertRaises(ValueError):
            new.submission(base, {"0.bias": local["0.bias"]}, new.members[0], 1)

    def test_manifest_is_deterministic(self):
        make = lambda: UnifiedAttack(spec("legacy-image", "label_random", fraction=.5), STRATA, 42, OWNER, LABELS)
        self.assertEqual(make().manifest(), make().manifest())


if __name__ == "__main__":
    unittest.main()
