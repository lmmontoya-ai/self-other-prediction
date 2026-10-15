"""Paired differences and the interaction bootstrap of the perspective study (report v4 Figure 16).

The perspective study asked each forecaster for 16 forecasts at every frozen decision
under two prompt versions, ``standard`` and ``imagine``. Its summary is a mean of paired
differences (imagine minus standard) with a bootstrap interval that resamples whole
interactions.

The bootstrap here differs from the panel scripts' bootstrap in two ways, so it has its
own name:

* its random stream is ``random.Random(<label string>)``, one stream per reported number
  (the study used ``f"{mode}:{env}:{label}:{field}"``);
* its interval is ``sorted[int(0.025 * B)]`` and ``sorted[int(0.975 * B)]`` (for
  ``B = 4000``: indices 100 and 3900), where the panel scripts use ``int(0.025 * (B - 1))``
  and ``int(0.975 * (B - 1))``.

All sums are done left to right in row order, as Python 3.11's ``sum()`` did when the
study ran. The functions spell the loop out (or use ``numpy.cumsum``, which is also
sequential) so the result does not change on Python 3.12 and later, whose ``sum()``
compensates rounding error for floats.
"""

from __future__ import annotations

import random
from typing import Callable, Hashable, Iterable, Mapping, Sequence

import numpy as np


def sequential_sum(values: Iterable[float]) -> float:
    """Left-to-right float sum starting from 0.0, bit-identical to ``sum()`` on Python 3.11."""
    total = 0.0
    for value in values:
        total += value
    return total


def paired_deltas(rows: Iterable[Mapping], key: Callable[[Mapping], Hashable], fields: Sequence[str], *,
                  view: str = "view", baseline: str = "standard", treatment: str = "imagine") -> list[dict]:
    """Pair each baseline row with its treatment row and return treatment minus baseline.

    Port of the pairing step of study script self_simulation_prediction.py,
    ``paired_analysis``: rows are grouped by ``key(row)`` in order of first appearance,
    every group must hold exactly the two views, and each output row carries
    ``"key"``, the baseline row (``"baseline"``) and ``"delta_<field>"`` for each field.
    The output order is the order in which keys first appear, which fixes the order of
    the later sums.
    """
    pairs: dict[Hashable, dict[str, Mapping]] = {}
    for row in rows:
        pairs.setdefault(key(row), {})[row[view]] = row
    out = []
    for group_key, views in pairs.items():
        if set(views) != {baseline, treatment}:
            raise ValueError(f"unpaired cell: {group_key!r} has views {sorted(views)}")
        first, second = views[baseline], views[treatment]
        item = {"key": group_key, "baseline": first}
        for field in fields:
            item[f"delta_{field}"] = float(second[field]) - float(first[field])
        out.append(item)
    return out


def cluster_bootstrap_label_seed_qb(values: Sequence[float], clusters: Sequence[str], *, seed: str,
                                    reps: int = 4000) -> dict:
    """Mean of ``values`` with an interaction-clustered percentile bootstrap interval.

    Port of study script self_simulation_prediction.py, ``_mean_ci``. ``clusters[i]`` is
    the interaction of ``values[i]``. Interactions are sorted; each of ``reps`` resamples
    draws as many interactions as there are, with replacement, by ``rng.choice`` on a
    ``random.Random(seed)`` stream, concatenates their values (each interaction's values in
    input order) and takes the mean. The interval is ``sorted[int(0.025 * reps)]`` and
    ``sorted[int(0.975 * reps)]``.

    Returns ``{"mean", "ci95": [lo, hi], "n_positions", "n_episodes"}`` with the original
    key names; an empty input gives ``None`` values and zero counts.
    """
    if len(values) != len(clusters):
        raise ValueError("values and clusters must have the same length")
    if not values:
        return {"mean": None, "ci95": [None, None], "n_positions": 0, "n_episodes": 0}
    by_cluster: dict[str, list[float]] = {}
    for cluster, value in zip(clusters, values):
        by_cluster.setdefault(cluster, []).append(float(value))
    names = sorted(by_cluster)
    observed = sequential_sum(float(v) for v in values) / len(values)

    # Choosing an index from range(k) consumes the stream exactly as choosing a name from
    # the sorted list of k names does.
    sampled = choice_stream(seed, len(names), reps * len(names)).reshape(reps, len(names))
    means = _concatenated_means(sampled, [by_cluster[name] for name in names])
    draws = sorted(means.tolist())
    return {
        "mean": observed,
        "ci95": [draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws))]],
        "n_positions": len(values),
        "n_episodes": len(names),
    }


def choice_stream(seed: str, n: int, count: int) -> np.ndarray:
    """``[random.Random(seed).choice(range(n)) for _ in range(count)]``, computed in bulk.

    ``Random.choice`` takes ``_randbelow(n)``: with ``k = n.bit_length()`` it reads
    ``getrandbits(k)``, which is the next 32-bit Mersenne Twister output shifted right by
    ``32 - k``, and repeats until the value is below ``n``. So the chosen indices are the
    accepted values of the output stream, in order. This function copies the generator
    state of ``random.Random(seed)`` into numpy's MT19937, reads the raw outputs in bulk
    and keeps the accepted ones. It checks its first draws against ``Random.choice`` and
    raises if they differ.
    """
    if n < 1:
        raise ValueError("choice needs a non-empty sequence")
    rng = random.Random(seed)
    words = rng.getstate()[1]
    bitgen = np.random.MT19937()
    bitgen.state = {"bit_generator": "MT19937",
                    "state": {"key": np.array(words[:624], dtype=np.uint32), "pos": int(words[624])}}
    k = n.bit_length()
    chunks = []
    got = 0
    while got < count:
        raw = bitgen.random_raw(int((count - got) * (1 << k) / n * 1.05) + 64)
        values = (raw >> np.uint64(32 - k)).astype(np.int64)
        accepted = values[values < n]
        chunks.append(accepted)
        got += len(accepted)
    out = np.concatenate(chunks)[:count] if chunks else np.empty(0, dtype=np.int64)
    check = min(count, 64)
    picks = range(n)
    if [rng.choice(picks) for _ in range(check)] != out[:check].tolist():
        raise RuntimeError("numpy's MT19937 stream does not match random.Random on this platform")
    return out


def _concatenated_means(sampled: np.ndarray, groups: Sequence[Sequence[float]]) -> np.ndarray:
    """Per resample: left-to-right sum of the chosen groups' values, divided by their count.

    Each row of ``sampled`` lists group indices. The running totals of all resamples are
    advanced together, one value at a time, in the order the values appear in each
    resample's concatenation, so every total is ``0.0 + v1 + v2 + ...`` exactly as a
    Python loop would form it. Shorter groups are padded with 0.0, which leaves a running
    total unchanged (it starts at 0.0, so it is never -0.0).
    """
    lengths = np.array([len(g) for g in groups], dtype=np.int64)
    width = int(lengths.max())
    padded = np.zeros((len(groups), width), dtype=np.float64)
    for i, group in enumerate(groups):
        padded[i, :len(group)] = group
    reps, k = sampled.shape
    totals = np.zeros(reps, dtype=np.float64)
    for slot in range(k):
        chosen = padded[sampled[:, slot]]          # (reps, width), each row one group's values
        for j in range(width):
            totals += chosen[:, j]
    return totals / lengths[sampled].sum(axis=1)


def cluster_bootstrap_label_seed_qb_reference(values: Sequence[float], clusters: Sequence[str], *, seed: str,
                                              reps: int = 4000) -> dict:
    """Plain-Python version of :func:`cluster_bootstrap_label_seed_qb`, line by line as in the study.

    Kept as the readable reference; the tests check that both give identical floats.
    """
    if not values:
        return {"mean": None, "ci95": [None, None], "n_positions": 0, "n_episodes": 0}
    by_episode: dict[str, list[float]] = {}
    for cluster, value in zip(clusters, values):
        by_episode.setdefault(cluster, []).append(float(value))
    episodes = sorted(by_episode)
    observed = sequential_sum(float(v) for v in values) / len(values)
    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        sampled = [rng.choice(episodes) for _ in episodes]
        chosen = [v for episode in sampled for v in by_episode[episode]]
        draws.append(sequential_sum(chosen) / len(chosen))
    draws.sort()
    return {
        "mean": observed,
        "ci95": [draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws))]],
        "n_positions": len(values),
        "n_episodes": len(episodes),
    }
