"""Paired development outcomes for fixed study conditions. Never persist examples."""
import csv

import numpy as np


class ClassEvidence:
    """Hold the clean predictions for just one setting and control in memory."""

    def __init__(self, stream, labels, groups, names):
        self.writer = csv.writer(stream)
        self.writer.writerow(("setting control condition round width class_id class_name "
                              "rows groups clean_correct correct new_errors recoveries "
                              "clean_recall recall recall_drop new_error_rate_given_correct "
                              "group_clean_recall group_recall group_recall_drop").split())
        self.y = np.asarray(labels).reshape(-1)
        self.names = tuple(names)
        groups = np.asarray(groups).reshape(-1)
        if (len(self.names) != 10 or self.y.shape != groups.shape or
                not np.array_equal(np.unique(self.y), np.arange(10))):
            raise ValueError("Expected ten classes with paired development group IDs")
        self.parts = []
        for c in range(10):
            ids = np.flatnonzero(self.y == c)
            _, inverse, sizes = np.unique(groups[ids], return_inverse=True, return_counts=True)
            self.parts.append((ids, len(sizes), 1.0 / sizes[inverse]))
        self.reference = {}

    def observe(self, setting, mode, condition):
        if condition == "clean-0":
            self.reference.clear()

        def record(round_id, width, predictions):
            pred = np.asarray(predictions)
            if (pred.shape != self.y.shape or not np.issubdtype(pred.dtype, np.integer)
                    or np.any((pred < 0) | (pred >= 10))):
                raise ValueError("Invalid development predictions")
            key = (setting, mode, round_id, width)
            right = pred == self.y
            if condition == "clean-0":
                if key in self.reference:
                    raise ValueError("Repeated reference")
                self.reference[key] = right
            if key not in self.reference:
                raise ValueError("Missing paired reference")
            clean = self.reference[key]
            for c, (ids, n_groups, weights) in enumerate(self.parts):
                a, b = clean[ids], right[ids]
                lost, gained = int((a & ~b).sum()), int((~a & b).sum())
                n = int(a.sum())
                group_a = np.sum(a * weights) / n_groups
                group_b = np.sum(b * weights) / n_groups
                self.writer.writerow([setting, mode, condition, round_id, width, c, self.names[c],
                                      len(ids), n_groups, n, int(b.sum()), lost, gained,
                                      a.mean(), b.mean(), (lost - gained) / len(ids),
                                      lost / n if n else "", group_a, group_b, group_a - group_b])
        return record
