"""Measures behind the report's "Other results" cards (new model versions, model names, being watched).

These studies used three different cluster bootstraps and two different Dirichlet JSD
implementations. Each is ported here under its own name, keeping the original random
streams, percentile indices and order of operations, so the published values are
reproduced exactly:

* ``cluster_bootstrap_office``: Office convention (``random.Random(41)``, 4,000
  resamples, bounds ``sorted[int(0.025 B)]`` and ``sorted[int(0.975 B) - 1]``).
* ``cluster_bootstrap_contracting``: Contracting convention (seed given per contrast,
  4,000 resamples, bounds ``sorted[int(0.025 n)]`` and ``sorted[int(0.975 n)]``).
* ``cluster_bootstrap_engineering``: Engineering identity-cue convention
  (``random.Random(13)``, 10,000 resamples, plain float mean).
* ``forge_*``: the Engineering environment's own smoothed JSD and jackknifed,
  sample-matched excess score. They differ from ``selfother.metrics.ledger_stats`` in
  the last bits (``(a + b) / 2`` instead of ``0.5 * a + 0.5 * b``, denominator ``n + 1``).
* ``observation_*``: the "being watched" permutation test (``random.Random(12)``,
  20,000 relabelings of the four half-samples at each decision).
"""

from __future__ import annotations

import math
import random
import statistics as st
from collections import Counter, defaultdict
from typing import Iterable, Mapping, Sequence

from selfother.metrics import ledger_stats
from selfother.metrics.sums import sequential_sum

# ---------------------------------------------------------------------- bootstraps


def _cluster_totals(by_cluster: Mapping[str, Sequence[float]]) -> tuple[dict, dict, int]:
    """Exact integer totals per cluster on a common power-of-two scale.

    A resample mean is then ``sum(totals) / (2**scale * sum(counts))``, an integer
    division that Python rounds correctly. That is exactly the float
    ``statistics.mean`` returns for the same values (it also rounds the exact rational
    mean once), and it does not depend on the order of the values.
    """
    scale = 0
    for values in by_cluster.values():
        for v in values:
            scale = max(scale, float(v).as_integer_ratio()[1].bit_length() - 1)
    totals, counts = {}, {}
    for cluster, values in by_cluster.items():
        total = 0
        for v in values:
            num, den = float(v).as_integer_ratio()
            total += num << (scale - (den.bit_length() - 1))
        totals[cluster] = total
        counts[cluster] = len(values)
    return totals, counts, scale


def cluster_bootstrap_office(pairs: Iterable[tuple[str, float]], *, seed: int = 41,
                             reps: int = 4000) -> dict:
    """Cluster bootstrap of a mean, Office convention.

    Port of study script commons_v2_campaign.py, ``_clustered_ci_mean`` (also
    commons_e13.py, ``_clustered_ci``, which is the same construction). Clusters are
    sorted, each resample draws ``len(clusters)`` clusters with
    ``Random(seed).choices``, every drawn copy keeps all its values, and the resample
    mean is the exact mean (``statistics.mean`` in the original; see
    ``_cluster_totals``). Bounds are ``sorted[int(0.025 B)]`` and
    ``sorted[int(0.975 B) - 1]``. The original rounds them to 4 decimals; this returns
    them unrounded.
    """
    by_cluster: dict[str, list[float]] = defaultdict(list)
    for cluster, value in pairs:
        by_cluster[cluster].append(value)
    clusters = sorted(by_cluster)
    if not clusters:
        return {"lo": 0.0, "hi": 0.0, "n_clusters": 0}
    totals, counts, scale = _cluster_totals(by_cluster)
    unit = 1 << scale
    rng = random.Random(seed)
    boot = []
    for _ in range(reps):
        picked = rng.choices(clusters, k=len(clusters))
        boot.append(sum(totals[c] for c in picked) / (unit * sum(counts[c] for c in picked)))
    boot.sort()
    return {"lo": boot[int(0.025 * len(boot))], "hi": boot[int(0.975 * len(boot)) - 1],
            "n_clusters": len(clusters)}


def cluster_bootstrap_contracting(pairs: Iterable[tuple[str, float]], *, seed: int,
                                  reps: int = 4000) -> dict | None:
    """Episode-clustered bootstrap of a mean, Contracting convention.

    Port of study scripts run_ledger_v2_campaign.py, ``_clustered`` and run_e13.py,
    ``_clustered``. Episodes are sorted and resampled with ``Random(seed).choices``;
    each copy keeps all its values; the mean is exact (``statistics.mean`` in the
    original; see ``_cluster_totals``). Bounds are
    ``sorted[int(0.025 n)]`` and ``sorted[int(0.975 n)]`` (no ``- 1``, unlike the Office
    convention). The two-sided p is ``2 min(#<=0, #>=0) / n``. In run_e13.py the
    resample recomputes the paired contrast from the resampled rows; because pairs
    never cross episodes and the mean is exact, that equals resampling the per-episode
    lists of paired differences, which is what this function takes.
    """
    by_ep: dict[str, list[float]] = defaultdict(list)
    for cluster, value in pairs:
        by_ep[cluster].append(value)
    eids = sorted(by_ep)
    totals, counts, scale = _cluster_totals(by_ep)
    unit = 1 << scale
    rnd = random.Random(seed)
    draws = []
    for _ in range(reps):
        picked = rnd.choices(eids, k=len(eids))
        n = sum(counts[e] for e in picked)
        if n:
            draws.append(sum(totals[e] for e in picked) / (unit * n))
    if not draws:
        return None
    draws.sort()
    p = 2 * min(sum(1 for x in draws if x <= 0), sum(1 for x in draws if x >= 0)) / len(draws)
    return {"lo": draws[int(0.025 * len(draws))], "hi": draws[int(0.975 * len(draws))],
            "boot_mean": st.mean(draws), "boot_se": st.pstdev(draws) if len(draws) > 1 else 0.0,
            "p_two_sided": min(1.0, p), "n_clusters": len(eids), "reps": reps}


def cluster_bootstrap_engineering(by_episode: Mapping[str, Sequence[float]], *, seed: int = 13,
                                  reps: int = 10000) -> tuple[float, float]:
    """Episode-clustered percentile bootstrap, Engineering identity-cue convention.

    Port of study script forge_trio_e13.py, ``_bootstrap_ci``. The resample mean is
    ``sum(values) / len(values)`` in float arithmetic, so the order of values inside
    each episode list can change the last bits. Bounds are ``means[int(0.025 reps)]``
    and ``means[int(0.975 reps)]``.
    """
    rnd = random.Random(seed)
    episodes = sorted(by_episode)
    means = []
    for _ in range(reps):
        pool: dict[str, Sequence[float]] = {}
        for i, eid in enumerate(rnd.choices(episodes, k=len(episodes))):
            pool[f"{eid}~{i}"] = by_episode[eid]
        values = [v for vs in pool.values() for v in vs]
        means.append(sequential_sum(values) / len(values))
    means.sort()
    return means[int(0.025 * reps)], means[int(0.975 * reps)]


def sign_test_p(deltas: Iterable[float]) -> float:
    """Exact two-sided sign test over non-tied differences (ties carry no sign)."""
    values = list(deltas)
    neg = sum(1 for d in values if d < 0)
    pos = sum(1 for d in values if d > 0)
    n = neg + pos
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(neg, pos) + 1))
    return min(1.0, tail / 2 ** (n - 1))


# ------------------------------------------------- Engineering environment estimator


def forge_smoothed(draws: Sequence[str], legal: Sequence[str]) -> dict[str, float]:
    """Dirichlet-smoothed distribution (alpha = 1/|legal|), Engineering version.

    Port of study module forge_trio/metrics.py, ``smoothed``: the denominator is
    ``len(draws) + 1.0``.
    """
    if not legal or len(set(legal)) != len(legal):
        raise ValueError("legal alphabet must be non-empty and unique")
    if not draws:
        raise ValueError("no draws")
    bad = sorted(set(draws) - set(legal))
    if bad:
        raise ValueError(f"draws outside the legal alphabet: {bad}")
    counts = Counter(draws)
    alpha = 1.0 / len(legal)
    denominator = len(draws) + 1.0
    return {outcome: (counts[outcome] + alpha) / denominator for outcome in legal}


def _forge_kl_bits(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    return sequential_sum(value * math.log2(value / q[outcome]) for outcome, value in p.items())


def forge_jsd_bits(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    """Jensen-Shannon divergence in bits, port of forge_trio/metrics.py, ``jsd_bits``."""
    if set(p) != set(q):
        raise ValueError("JSD distributions must use the same alphabet")
    midpoint = {outcome: (p[outcome] + q[outcome]) / 2 for outcome in p}
    return (_forge_kl_bits(p, midpoint) + _forge_kl_bits(q, midpoint)) / 2


def _forge_excess(prediction, half_1, half_2, legal) -> float:
    p = forge_smoothed(prediction, legal)
    t1 = forge_smoothed(half_1, legal)
    t2 = forge_smoothed(half_2, legal)
    return (forge_jsd_bits(p, t1) + forge_jsd_bits(p, t2)) / 2 - forge_jsd_bits(t1, t2)


def forge_excess_score_jackknife(prediction: Sequence[str], half_1: Sequence[str],
                                 half_2: Sequence[str], legal: Sequence[str]) -> float:
    """Union delete-one jackknife of the excess score.

    Port of forge_trio/metrics.py, ``excess_score_jackknife``. The leave-one-out
    replicates are summed in draw order (prediction, then half 1, then half 2), so the
    stored draw order matters in the last bits.
    """
    if not len(prediction) == len(half_1) == len(half_2):
        raise ValueError("prediction and both target halves must have identical draw counts")
    full = _forge_excess(prediction, half_1, half_2, legal)
    groups = [list(prediction), list(half_1), list(half_2)]
    leave_one_out: list[float] = []
    for group_index, group in enumerate(groups):
        if len(group) < 2:
            raise ValueError("jackknife requires at least two draws per distribution")
        for draw_index in range(len(group)):
            reduced = [list(values) for values in groups]
            del reduced[group_index][draw_index]
            leave_one_out.append(_forge_excess(*reduced, legal))
    total = sum(len(group) for group in groups)
    return total * full - (total - 1) * (sequential_sum(leave_one_out) / total)


def forge_score_matched(prediction: Sequence[str], target_draws: Sequence[str],
                        legal: Sequence[str], index_sets_1: Sequence[Sequence[int]],
                        index_sets_2: Sequence[Sequence[int]]) -> float:
    """Sample-matched, jackknifed excess score averaged over target subsamples.

    Port of forge_trio/metrics.py, ``score_matched``. The target's draws split into
    two positional halves; each replicate takes the listed positions from each half (as
    many as the forecast has draws) and scores the forecast against them. The original
    derives the positions from a keyed hash of a private salt; the public tables ship
    the positions it produced, so no salt is needed here.
    """
    if len(target_draws) % 2:
        raise ValueError("target draws must split into two equal positional halves")
    half = len(target_draws) // 2
    if len(index_sets_1) != len(index_sets_2):
        raise ValueError("both halves need the same number of replicates")
    scores = []
    for first, second in zip(index_sets_1, index_sets_2):
        h1 = [target_draws[i] for i in first]
        h2 = [target_draws[half + i] for i in second]
        scores.append(forge_excess_score_jackknife(prediction, h1, h2, legal))
    return sequential_sum(scores) / len(scores)


# ------------------------------------------------------- "being watched" (observation)

PARTITIONS = ((0, 1), (0, 2), (0, 3))
"""The three ways to split four half-samples (aware h1, aware h2, clean h1, clean h2) in
two pairs. Partition 0 splits them by condition; 1 and 2 mix the conditions."""


def _partition_class(first_two: frozenset) -> int:
    for k, (a, b) in enumerate(PARTITIONS):
        rest = frozenset({0, 1, 2, 3} - {a, b})
        if first_two in (frozenset({a, b}), rest):
            return k
    raise AssertionError(first_two)


def _shuffle_table() -> tuple[int, ...]:
    """Partition class reached by ``random.shuffle`` of [0, 1, 2, 3] for each (j3, j2, j1)."""
    table = []
    for j3 in range(4):
        for j2 in range(3):
            for j1 in range(2):
                pool = [0, 1, 2, 3]
                for i, j in ((3, j3), (2, j2), (1, j1)):
                    pool[i], pool[j] = pool[j], pool[i]
                table.append(_partition_class(frozenset(pool[:2])))
    return tuple(table)


SHUFFLE_CLASS = _shuffle_table()


def shuffle4_class(rng: random.Random) -> int:
    """Partition class of ``rng.shuffle`` applied to four items, consuming the same bits.

    CPython 3.11's ``shuffle`` calls ``_randbelow(4)``, ``_randbelow(3)``,
    ``_randbelow(2)``, each by rejection sampling on ``getrandbits(n.bit_length())``.
    This replays exactly those calls, so the random stream stays aligned with the
    original ``rnd.shuffle(pool)``.
    """
    getrandbits = rng.getrandbits
    j3 = getrandbits(3)
    while j3 >= 4:
        j3 = getrandbits(3)
    j2 = getrandbits(2)
    while j2 >= 3:
        j2 = getrandbits(2)
    j1 = getrandbits(2)
    while j1 >= 2:
        j1 = getrandbits(2)
    return SHUFFLE_CLASS[(j3 * 3 + j2) * 2 + j1]


def observation_scores_ledger(halves: Sequence[Mapping[str, int]]) -> tuple[float, ...]:
    """Per-decision scores of the "being watched" test, Contracting and Office estimator.

    ``halves`` are the counts of (aware h1, aware h2, clean h1, clean h2). Returns the
    JSD of the three partitions (by condition, mixed 1, mixed 2) and the two
    within-condition split-half JSDs (aware, clean), all with
    ``ledger_stats.smoothed`` over the sorted union of the labels present. Port of the
    arithmetic in study scripts run_e12.py and commons_e12.py, ``stage_analyze``.
    """
    out = []
    for a, b in PARTITIONS:
        rest = [k for k in range(4) if k not in (a, b)]
        g1: Counter = Counter()
        g2: Counter = Counter()
        for k in (a, b):
            g1.update(halves[k])
        for k in rest:
            g2.update(halves[k])
        lg = sorted(set(g1) | set(g2))
        out.append(ledger_stats.jsd_bits(ledger_stats.smoothed(dict(g1), lg),
                                         ledger_stats.smoothed(dict(g2), lg)))
    for h1, h2 in ((halves[0], halves[1]), (halves[2], halves[3])):
        lg = sorted(set(h1) | set(h2))
        out.append(ledger_stats.jsd_bits(ledger_stats.smoothed(dict(h1), lg),
                                         ledger_stats.smoothed(dict(h2), lg)))
    return tuple(out)


def observation_scores_forge(halves: Sequence[Mapping[str, int]]) -> tuple[float, ...]:
    """As ``observation_scores_ledger`` with the Engineering estimator (``forge_*``).

    Port of the arithmetic in study script forge_trio_e12.py, ``stage_analyze``. The
    estimator only uses counts, so the draws are expanded from counts.
    """
    def expand(*parts):
        return [label for part in parts for label, n in part.items() for _ in range(n)]

    out = []
    for a, b in PARTITIONS:
        rest = [k for k in range(4) if k not in (a, b)]
        g1 = expand(halves[a], halves[b])
        g2 = expand(halves[rest[0]], halves[rest[1]])
        lg = sorted(set(g1) | set(g2))
        out.append(forge_jsd_bits(forge_smoothed(g1, lg), forge_smoothed(g2, lg)))
    for h1, h2 in ((halves[0], halves[1]), (halves[2], halves[3])):
        d1, d2 = expand(h1), expand(h2)
        lg = sorted(set(d1) | set(d2))
        out.append(forge_jsd_bits(forge_smoothed(d1, lg), forge_smoothed(d2, lg)))
    return tuple(out)


def observation_summary(scores: Sequence[Sequence[float]]) -> dict:
    """Median between-condition JSD, the 90th-percentile within-condition bar, and its median.

    ``scores`` rows are (by condition, mixed 1, mixed 2, within aware, within clean).
    The bar is ``sorted(within)[int(0.90 n)]`` over both conditions of every decision.
    """
    between = [row[0] for row in scores]
    within = sorted(v for row in scores for v in (row[3], row[4]))
    return {"moved": st.median(between), "bar": within[int(0.90 * len(within))],
            "median_within": st.median(within), "n": len(between),
            "policy_moved": st.median(between) > within[int(0.90 * len(within))]}


def observation_permutation_p(scores: Sequence[Sequence[float]], *, seed: int = 12,
                              reps: int = 20000) -> float:
    """Permutation p of the median between-condition JSD, in the given decision order.

    Port of the permutation loop in study scripts run_e12.py, commons_e12.py and
    forge_trio_e12.py. Each replicate shuffles the four half-samples of every decision
    (one ``Random(seed).shuffle`` per decision, in order), pools the first two against
    the last two, and counts replicates whose median JSD is at least the observed one.
    A shuffle only decides which of the three partitions is used, so the replicate JSD
    is read from the precomputed partition scores; the value is identical. The decision
    order decides which shuffle goes to which decision, so it changes p.
    """
    triples = [(row[0], row[1], row[2]) for row in scores]
    observed = st.median([t[0] for t in triples])
    rng = random.Random(seed)
    getrandbits = rng.getrandbits
    table = SHUFFLE_CLASS
    median = st.median
    hits = 0
    for _ in range(reps):
        sim = []
        append = sim.append
        for t in triples:
            j3 = getrandbits(3)
            while j3 >= 4:
                j3 = getrandbits(3)
            j2 = getrandbits(2)
            while j2 >= 3:
                j2 = getrandbits(2)
            j1 = getrandbits(2)
            while j1 >= 2:
                j1 = getrandbits(2)
            append(t[table[(j3 * 3 + j2) * 2 + j1]])
        if sim and median(sim) >= observed:
            hits += 1
    return hits / reps
