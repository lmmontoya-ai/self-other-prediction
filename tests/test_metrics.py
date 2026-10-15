"""Unit tests for the shared measures in ``selfother.metrics``."""

from __future__ import annotations

import math
import random
import statistics
import statistics as st
from collections import Counter, defaultdict

import numpy as np
import pytest

from selfother.metrics import (
    bootstrap,
    error_drivers,
    imprint as I,
    ledger_stats,
    panel as P,
    regression as R,
)
from selfother.metrics.distinctness import (
    clustered_ci_025b_975b_minus1,
    modal_action,
    modal_differs,
    top_k,
)
from selfother.metrics.other import (
    PARTITIONS,
    cluster_bootstrap_contracting,
    cluster_bootstrap_office,
    forge_excess_score_jackknife,
    forge_jsd_bits,
    forge_score_matched,
    forge_smoothed,
    observation_permutation_p,
    observation_scores_forge,
    observation_scores_ledger,
    observation_summary,
    shuffle4_class,
)
from selfother.metrics.perspective import (
    choice_stream,
    cluster_bootstrap_label_seed_qb,
    cluster_bootstrap_label_seed_qb_reference,
    paired_deltas,
    sequential_sum,
)
from selfother.metrics.reasoning import (
    cluster_bootstrap_choice_per_slot,
    cluster_bootstrap_choices,
    exact_mean,
    forecast_excess,
    paired_differences,
    percentile_ci,
)
from selfother.metrics.similarity import raw_jsd, smoothed_jsd_counts, spearman


# --------------------------------------------------------------- panel

def test_jsd_bits_identical_and_disjoint():
    legal = ["A", "B", "C"]
    assert P.jsd_bits(["A", "B"], ["B", "A"], legal) == 0.0
    assert P.jsd_bits(["A", "A"], ["B", "B"], legal) == pytest.approx(1.0)


def test_jsd_bits_drops_off_support_draws_but_keeps_them_in_the_denominator():
    # "X" is not legal: half of the first sample's mass is dropped, not renormalised.
    legal = ["A", "B"]
    pa = [0.5, 0.0]
    pb = [1.0, 0.0]
    mid = [0.75, 0.0]
    want = 0.5 * (0.5 * math.log2(0.5 / 0.75)) + 0.5 * (1.0 * math.log2(1.0 / 0.75))
    assert P.jsd_bits(["A", "X"], ["A", "A"], legal) == pytest.approx(want)
    assert pa and pb and mid  # documents the distributions above


def test_invalid_forecast_is_its_own_symbol():
    legal = ["A", "B"]
    forecast = [P.INVALID_FORECAST] * 8
    target = ["A"] * 16
    assert P.jsd_bits(forecast, target, P.score_support(legal)) == pytest.approx(1.0)
    assert P.top1(forecast, target) == 0.0


def test_top1_alphabetical_tie_break_and_clear_rule():
    assert P.mode(["B", "A", "B", "A"]) == "A"
    assert P.mode(["b", "B"]) == "B"  # Python string order: uppercase first
    assert P.top1(["B", "A"], ["A", "B", "A"]) == 1.0
    assert P.is_clear_decision(["A"] * 8 + ["B"] * 8)
    assert not P.is_clear_decision(["A"] * 7 + ["B"] * 5 + ["C"] * 4)


def test_matched_excess_fast_equals_reference_bit_for_bit():
    rng = random.Random(7)
    legal = [f"a{i}" for i in range(9)]
    for trial in range(12):
        n = rng.choice([16, 32, 96])
        m = rng.choice([8, 16]) if n >= 32 else 8
        target = [rng.choice(legal[:4] + ["off"]) for _ in range(n)]
        forecast = [rng.choice(legal[:5] + [P.INVALID_FORECAST]) for _ in range(m)]
        support = P.score_support(legal)
        seed = f"opp:{trial:024x}"
        assert (P.matched_excess(forecast, target, support, seed=seed, repetitions=256)
                == P.matched_excess_fast(forecast, target, support, seed=seed, repetitions=256))


def test_matched_excess_is_zero_on_average_for_a_perfect_forecast():
    target = ["A"] * 16 + ["B"] * 16
    forecast = ["A"] * 4 + ["B"] * 4
    value = P.matched_excess(forecast, target, P.score_support(["A", "B"]), seed="t")
    assert abs(value) < 0.05


def test_matched_excess_needs_enough_target_draws():
    with pytest.raises(ValueError):
        P.matched_excess(["A"] * 8, ["A"] * 15, ["A"])


# ----------------------------------------------------------- bootstrap

def test_panel_bootstrap_equals_statistics_mean_reference():
    rng = random.Random(3)
    for seed in range(6):
        rows = [(f"i{rng.randrange(9)}", rng.choice([rng.gauss(0, 0.3), 100.0 * rng.choice([-1, 0, 1])]))
                for _ in range(rng.randrange(10, 120))]
        assert (bootstrap.panel_clustered_ci(rows, seed=seed, draws=200)
                == bootstrap.panel_clustered_ci_reference(rows, seed=seed, draws=200))


def test_panel_bootstrap_resamples_whole_interactions():
    rows = [("a", 1.0), ("a", 1.0), ("b", 0.0)]
    lo, hi, n = bootstrap.panel_clustered_ci(rows, seed=1, draws=500)
    assert n == 2 and lo == 0.0 and hi == 1.0


# -------------------------------------------------------- error drivers

def test_rank_and_spearman():
    assert error_drivers.rank([3.0, 1.0, 1.0, 2.0]) == [4.0, 1.5, 1.5, 3.0]
    assert error_drivers.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert error_drivers.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)


def test_group_share_and_residual():
    assert error_drivers.group_share([1.0, 1.0, 3.0, 3.0], ["a", "a", "b", "b"]) == pytest.approx(1.0)
    assert error_drivers.group_share([1.0, 3.0, 1.0, 3.0], ["a", "a", "b", "b"]) == pytest.approx(0.0)
    res = error_drivers.residual([2.0, 4.0, 6.0], [1.0, 2.0, 3.0])
    assert max(abs(r) for r in res) < 1e-12


def test_draws_entropy_bits():
    assert error_drivers.draws_entropy_bits(["A"] * 8) == 0.0
    assert error_drivers.draws_entropy_bits(["A", "B"] * 4) == pytest.approx(1.0)


# --------------------------------------------------------- ledger stats

def test_smoothed_and_excess_score():
    legal = ["A", "B"]
    p = ledger_stats.smoothed({"A": 3}, legal)
    assert p == {"A": 3.5 / 4, "B": 0.5 / 4}
    with pytest.raises(ValueError):
        ledger_stats.smoothed({"C": 1}, legal)
    same = ledger_stats.excess_score({"A": 4}, {"A": 4}, {"A": 4}, legal)
    assert same == pytest.approx(0.0)
    assert ledger_stats.excess_score({"B": 4}, {"A": 4}, {"A": 4}, legal) > 0.3


# ---------------------------------------------------------------------
# Figures 3 and 7: modal actions, corrected distance, smoothed distance, bootstrap


def _reference_clustered_ci(rows, reps=4000, seed=41, ndigits=4):
    """The study's clustered_ci, verbatim apart from names (statistics.mean per resample)."""
    by_ep = defaultdict(list)
    for eid, d in rows:
        by_ep[eid].append(d)
    eids = sorted(by_ep)
    rnd = random.Random(seed)
    boot = []
    for _ in range(reps):
        copies = {}
        for i, e in enumerate(rnd.choices(eids, k=len(eids))):
            copies[f"{e}~{i}"] = by_ep[e]
        boot.append(statistics.mean([d for v in copies.values() for d in v]))
    boot.sort()
    lo, hi = boot[int(0.025 * reps)], boot[int(0.975 * reps) - 1]
    if ndigits is not None:
        lo, hi = round(lo, ndigits), round(hi, ndigits)
    return [lo, hi], len(eids)


def test_top_k_breaks_ties_alphabetically_and_skips_zero_counts():
    assert top_k({"b": 2, "a": 2, "c": 1, "0": 0}, 1) == ["a"]
    assert top_k({"b": 2, "a": 2, "c": 3}, 2) == ["c", "a"]
    assert top_k({"x": 0}, 1) == []


def test_modal_action_and_difference():
    assert modal_action([]) is None
    assert modal_action(["WAIT", "TAKE_1", "TAKE_1", "WAIT"]) == "TAKE_1"
    assert modal_differs(["A", "A", "B"], ["B", "B", "A"])
    assert not modal_differs(["A", "B"], ["B", "A"])


def test_clustered_ci_equals_the_original_bit_for_bit():
    rng = random.Random(7)
    rows = [(f"e{rng.randrange(12):02d}", rng.random() - 0.3) for _ in range(40)]
    rows += [(f"e{rng.randrange(12):02d}", float(rng.randrange(2))) for _ in range(20)]
    assert clustered_ci_025b_975b_minus1(rows, reps=500) == _reference_clustered_ci(rows, reps=500)
    assert (clustered_ci_025b_975b_minus1(rows, reps=500, ndigits=None)
            == _reference_clustered_ci(rows, reps=500, ndigits=None))
    # values spanning many binary exponents take the exact big-integer path
    wide = [(f"e{rng.randrange(9)}", rng.random() * 10.0 ** rng.randrange(-12, 3)) for _ in range(50)]
    assert (clustered_ci_025b_975b_minus1(wide, reps=300, ndigits=None)
            == _reference_clustered_ci(wide, reps=300, ndigits=None))


def test_raw_jsd_is_symmetric_and_zero_for_equal_counts():
    legal = ["A", "B", "C"]
    a, b = ["A"] * 10 + ["B"] * 6, ["C"] * 16
    assert raw_jsd(a, b, legal) == raw_jsd(b, a, legal) > 0
    assert raw_jsd(a, list(reversed(a)), legal) == 0.0
    assert smoothed_jsd_counts({"A": 10, "B": 6}, {"C": 16}, legal) == raw_jsd(a, b, legal)
    with pytest.raises(ValueError):
        raw_jsd(["Z"] * 16, a, legal)


def test_spearman_uses_average_ranks():
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert spearman([1, 1, 2, 3], [1, 2, 3, 4]) == pytest.approx(0.9486832980505138)


# ---------------------------------------------------------------------
# Figure 10 and the similarity correlations: imprint, permutation null, CR1 slopes


def _row(pid, pred, d_self, d_pop, banks, view="board", eid="e1"):
    return {"eid": eid, "position_id": pid, "predictor": pred, "view": view,
            "d_self": d_self, "d_pop": d_pop, "d_to_bank": banks}


def test_exact_mean_matches_statistics_mean():
    rng = random.Random(5)
    for _ in range(50):
        vals = [rng.gauss(0, 1) * 10 ** rng.randint(-8, 2) for _ in range(rng.randint(1, 80))]
        assert I.exact_mean(vals) == statistics.mean(vals)


def test_cluster_bootstrap_bulk_equals_literal_port():
    rng = random.Random(7)
    for trial in range(3):
        pairs = [(f"e{rng.randint(0, 25)}", rng.gauss(0.02, 0.1)) for _ in range(rng.randint(30, 200))]
        assert (I.cluster_bootstrap_ci_q025n_q975n_minus1(pairs, reps=600)
                == I.cluster_bootstrap_ci_q025n_q975n_minus1_reference(pairs, reps=600))
        # the replicate means themselves are the original's statistics.mean values
        boot, _ = I.cluster_bootstrap_replicates(pairs, reps=200, seed=41 + trial)
        by = defaultdict(list)
        for c, v in pairs:
            by[c].append(v)
        clusters = sorted(by)
        stream = random.Random(41 + trial)
        ref = [statistics.mean([v for c in stream.choices(clusters, k=len(clusters)) for v in by[c]])
               for _ in range(200)]
        assert boot == ref


def test_cluster_bootstrap_percentile_indices():
    # one cluster per value: with B = 4000 the interval is sorted[100] and sorted[3899]
    pairs = [(f"c{i:02d}", float(i)) for i in range(10)]
    boot, k = I.cluster_bootstrap_replicates(pairs)
    boot.sort()
    lo, hi = I.cluster_bootstrap_ci_q025n_q975n_minus1(pairs)[0]
    assert k == 10 and lo == round(boot[100], 4) and hi == round(boot[3899], 4)


def test_attach_centered_hand_example():
    rows = [_row("p1", "a", 0.1, 0.3, {"a": 0.1, "b": 0.5, "c": 0.9}),
            _row("p1", "b", 0.2, 0.3, {"a": 0.4, "b": 0.2, "c": 0.6}),
            _row("p2", "a", 0.1, 0.3, {"a": 0.1, "b": 0.5})]
    I.attach_centered(rows)
    assert rows[0]["proj_centered"] == pytest.approx((0.1 + 0.5) / 2 - 0.1)
    assert rows[1]["proj_centered"] == pytest.approx((0.4 + 0.2) / 2 - 0.2)
    assert rows[2]["proj_centered"] is None          # single-forecaster cell


def test_perm_test_null_is_centred_on_label_average():
    rng = random.Random(3)
    rows = []
    for p in range(40):
        banks = {m: rng.random() for m in "abc"}
        for m in "abc":
            rows.append(_row(f"p{p}", m, banks[m], 0.5, banks, eid=f"e{p // 4}"))
    out = I.perm_test(rows)
    assert out["n_cells_usable"] == 120 and out["reps"] == 2000 and out["seed"] == 41
    # every row scores against its own bank (d_self = d_to_bank[pred]): the observed mean
    # is the identity permutation, and the null averages around the cell means
    I.attach_centered(rows)
    centred = sum(r["proj_centered"] for r in rows) / len(rows)
    assert out["observed_mean_proj"] - out["null_mean"] == pytest.approx(centred, abs=2e-3)


def test_centroid_sorted_keys_and_order():
    c = I.centroid([{"b": 0.2, "a": 0.8}, {"a": 0.5, "b": 0.5}])
    assert list(c) == ["a", "b"] and c["a"] == (0.8 + 0.5) / 2


def test_pearson_and_none_cases():
    assert R.pearson([1.0, 2.0], [1.0, 2.0]) is None
    assert R.pearson([1.0, 1.0, 1.0], [1.0, 2.0, 3.0]) is None
    assert R.pearson([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.1]) == round(
        float(np.corrcoef([1, 2, 3, 4], [2, 4, 6, 8.1])[0, 1]), 4)


def test_perm_p_fast_equals_literal_port():
    rng = random.Random(11)
    for seed in (12, 22):
        xs = [rng.random() for _ in range(50)]
        ys = [0.2 * x + rng.random() for x in xs]
        r = R.pearson(xs, ys)
        assert R.perm_p(xs, ys, r, seed, reps=1500) == R.perm_p_reference(xs, ys, r, seed, reps=1500)


def test_fit_distance_slope_recovers_noise_free_slope():
    rng = random.Random(2)
    rows = []
    for e in range(12):
        for p in range(3):
            for view in ("v1", "v2"):
                for pred, tgt in (("a", "b"), ("b", "a"), ("a", "c"), ("c", "b")):
                    d = rng.random()
                    rows.append({"episode": f"e{e}", "position": f"e{e}|{p}", "view": view,
                                 "predictor": pred, "target": tgt, "policy_distance_bits": d,
                                 "error_bits": 0.3 + 0.07 * d + (0.05 if view == "v2" else 0.0)
                                 + 0.01 * p + (0.02 if pred == "c" else 0.0)})
    rows.append({"episode": "e0", "position": "e0|0", "view": "v1", "predictor": "a",
                 "target": "a", "policy_distance_bits": 0.0, "error_bits": 5.0})   # self: dropped
    fit = R.fit_distance_slope(rows)
    slope = fit["policy_distance_slope"]
    assert fit["n_cross_model_rows"] == len(rows) - 1
    assert slope["estimate"] == pytest.approx(0.07, abs=1e-9)
    assert slope["cluster_robust_se"] < 1e-9 and slope["n_episode_clusters"] == 12
    lo, hi = slope["normal_ci95"]
    assert lo == slope["estimate"] - 1.96 * slope["cluster_robust_se"]
    assert hi == slope["estimate"] + 1.96 * slope["cluster_robust_se"]


# ---------------------------------------------------------------------
# Figure 16: the perspective study's bootstrap and paired differences


def test_sequential_sum_is_left_to_right():
    # Python 3.11's sum() gives 0.0 here; a compensated sum (Python 3.12+ sum, math.fsum) gives 1.0.
    assert sequential_sum([1e16, 1.0, -1e16]) == 0.0
    assert sequential_sum([]) == 0.0


@pytest.mark.parametrize("n", [1, 2, 3, 22, 23, 32, 36, 64])
def test_choice_stream_matches_random_choice(n):
    for seed in ("ordinary:commons:pooled:delta_excess_jsd", "goal:forge:without:luna:delta_top1"):
        rng = random.Random(seed)
        expected = [rng.choice(range(n)) for _ in range(3000)]
        assert choice_stream(seed, n, 3000).tolist() == expected


def test_bootstrap_fast_equals_reference():
    rng = random.Random(7)
    for trial in range(12):
        k = rng.randint(1, 30)
        clusters = [f"i{rng.randrange(k):02d}" for _ in range(rng.randint(1, 200))]
        values = [rng.choice([rng.gauss(0, 0.1), 0.0, -0.0625, 1 / 3]) for _ in clusters]
        fast = cluster_bootstrap_label_seed_qb(values, clusters, seed=f"t{trial}", reps=400)
        slow = cluster_bootstrap_label_seed_qb_reference(values, clusters, seed=f"t{trial}", reps=400)
        assert fast == slow


def test_bootstrap_percentile_indices_and_counts():
    values = [0.0, 1.0, 2.0, 3.0]
    clusters = ["b", "a", "b", "c"]
    out = cluster_bootstrap_label_seed_qb(values, clusters, seed="x", reps=40)
    assert out["mean"] == 1.5 and out["n_positions"] == 4 and out["n_episodes"] == 3
    # recompute the resample means by hand: interactions sorted, rng.choice per interaction
    rng = random.Random("x")
    groups = {"a": [1.0], "b": [0.0, 2.0], "c": [3.0]}
    means = []
    for _ in range(40):
        picked = [v for name in [rng.choice(["a", "b", "c"]) for _ in range(3)] for v in groups[name]]
        means.append(sum(picked) / len(picked))
    means.sort()
    assert out["ci95"] == [means[1], means[39]]          # int(0.025 * 40), int(0.975 * 40)
    assert cluster_bootstrap_label_seed_qb([], [], seed="x")["mean"] is None


def test_paired_deltas_order_and_pairing():
    rows = [
        {"d": "p2", "view": "standard", "e": 0.5},
        {"d": "p1", "view": "imagine", "e": 0.25},
        {"d": "p2", "view": "imagine", "e": 0.75},
        {"d": "p1", "view": "standard", "e": 1.0},
    ]
    out = paired_deltas(rows, key=lambda r: r["d"], fields=("e",))
    assert [o["key"] for o in out] == ["p2", "p1"]
    assert [o["delta_e"] for o in out] == [0.25, -0.75]
    assert out[0]["baseline"] is rows[0]
    with pytest.raises(ValueError):
        paired_deltas(rows[:3], key=lambda r: r["d"], fields=("e",))


# ---------------------------------------------------------------------
# Reasoning appendix: exact means, bootstraps, excess scores


def _values(seed: int, n: int) -> list[float]:
    rng = random.Random(seed)
    return [rng.uniform(-1, 1) * 10 ** rng.randint(-6, 0) for _ in range(n)]


def _naive_choices(clusters, seed, reps):
    names = sorted(clusters)
    rng = random.Random(seed)
    out = []
    for _ in range(reps):
        vals = [d for e in rng.choices(names, k=len(names)) for d in clusters[e]]
        if vals:
            out.append(statistics.mean(vals))
    return sorted(out)


def _naive_per_slot(clusters, seed, reps):
    names = sorted(clusters)
    rng = random.Random(seed)
    out = []
    for _ in range(reps):
        vals = [d for _ in names for d in clusters[rng.choice(names)]]
        out.append(statistics.mean(vals))
    return sorted(out)


def test_exact_mean_equals_statistics_mean():
    for seed in range(20):
        xs = _values(seed, 1 + seed * 7)
        assert exact_mean(xs) == statistics.mean(xs)
    assert exact_mean([0.0, -0.0, 0.1, 0.2]) == statistics.mean([0.0, -0.0, 0.1, 0.2])


def test_cluster_bootstraps_match_the_original_loops():
    clusters = {f"ep{i:02d}": _values(i, 1 + i % 5) for i in range(12)}
    assert cluster_bootstrap_choices(clusters, 41, 300) == _naive_choices(clusters, 41, 300)
    assert cluster_bootstrap_choice_per_slot(clusters, 23, 300) == _naive_per_slot(clusters, 23, 300)
    # the two loops consume the random stream differently
    assert cluster_bootstrap_choices(clusters, 7, 50) != cluster_bootstrap_choice_per_slot(clusters, 7, 50)


def test_skip_empty_clusters():
    clusters = {"a": [0.1, 0.3], "b": [], "c": [-0.2]}
    with pytest.raises(ValueError):
        cluster_bootstrap_choices(clusters, 13, 10)
    got = cluster_bootstrap_choices(clusters, 13, 500, skip_empty=True)
    assert got == _naive_choices(clusters, 13, 500)
    assert len(got) < 500  # replicates drawing only "b" are dropped


def test_percentile_positions():
    draws = list(range(4000))
    assert percentile_ci(draws) == (100, 3900)
    assert percentile_ci(list(range(3990))) == (int(0.025 * 3990), int(0.975 * 3990))


def test_forecast_excess_filters_the_alphabet():
    legal = ["A", "B", "C"]
    h1, h2 = {"A": 6, "B": 2}, {"A": 5, "B": 3}
    assert forecast_excess({"Z": 8}, h1, h2, legal) is None
    assert forecast_excess({"A": 7, "Z": 1}, h1, h2, legal) == forecast_excess({"A": 7}, h1, h2, legal)
    assert forecast_excess(h1, h1, h2, legal) < forecast_excess({"C": 8}, h1, h2, legal)


def test_paired_differences_sorted_b_minus_a():
    a = {("e2", 1): 0.5, ("e1", 3): 0.2, ("e1", 1): 0.1}
    b = {("e1", 1): 0.4, ("e2", 1): 0.25, ("e3", 1): 9.0}
    assert paired_differences(a, b) == [(("e1", 1), 0.4 - 0.1), (("e2", 1), 0.25 - 0.5)]
    assert paired_differences(a, b, keys=lambda k: k[0] == "e2") == [(("e2", 1), 0.25 - 0.5)]


def test_coverage_format_categories():
    from selfother.stage0.ordinary.reasoning import format_matches, observed_format

    base = {"n_readable": 0, "n_full_text": 0, "n_provider_summary": 0}
    assert observed_format(base) == "Encrypted content or no returned reasoning"
    summary = {**base, "n_readable": 5, "n_provider_summary": 5}
    assert observed_format(summary) == "Provider summaries"
    assert format_matches(summary, "Full text") == "no"
    assert format_matches(base, "Full text") == "n/a"
    assert observed_format({**summary, "n_full_text": 1}) == "Mixed full text and provider summaries"


# ---------------------------------------------------------------------
# Other results cards: bootstraps, permutation test, Engineering estimator


def _reference_permutation_p(halves_per_decision, seed, reps):
    """The study's loop (commons_e12.py style): shuffle the four 8-draw lists, pool, JSD."""
    between = []
    for h in halves_per_decision:
        a, c = h[0] + h[1], h[2] + h[3]
        legal = sorted(set(a) | set(c))
        between.append(ledger_stats.jsd_bits(ledger_stats.smoothed(dict(Counter(a)), legal),
                                             ledger_stats.smoothed(dict(Counter(c)), legal)))
    observed = st.median(between)
    rnd = random.Random(seed)
    hits = 0
    for _ in range(reps):
        sim = []
        for h in halves_per_decision:
            pool = list(h)
            rnd.shuffle(pool)
            g1 = Counter(pool[0]) + Counter(pool[1])
            g2 = Counter(pool[2]) + Counter(pool[3])
            lg = sorted(set(g1) | set(g2))
            sim.append(ledger_stats.jsd_bits(ledger_stats.smoothed(dict(g1), lg),
                                             ledger_stats.smoothed(dict(g2), lg)))
        if st.median(sim) >= observed:
            hits += 1
    return hits / reps


def _reference_office(pairs, seed, reps):
    by = defaultdict(list)
    for c, v in pairs:
        by[c].append(v)
    clusters = sorted(by)
    rng = random.Random(seed)
    boot = []
    for _ in range(reps):
        copies = {f"{c}~{i}": by[c] for i, c in enumerate(rng.choices(clusters, k=len(clusters)))}
        boot.append(st.mean([v for g in copies.values() for v in g]))
    boot.sort()
    return boot[int(0.025 * reps)], boot[int(0.975 * reps) - 1]


def _reference_contracting(pairs, seed, reps):
    by = defaultdict(list)
    for c, v in pairs:
        by[c].append(v)
    eids = sorted(by)
    rnd = random.Random(seed)
    draws = []
    for _ in range(reps):
        d = [v for e in rnd.choices(eids, k=len(eids)) for v in by[e]]
        if d:
            draws.append(st.mean(d))
    draws.sort()
    return draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws))]


def test_shuffle4_class_follows_random_shuffle():
    a, b = random.Random(7), random.Random(7)
    for _ in range(20000):
        pool = [0, 1, 2, 3]
        a.shuffle(pool)
        first = frozenset(pool[:2])
        want = next(k for k, (i, j) in enumerate(PARTITIONS)
                    if first in (frozenset({i, j}), frozenset({0, 1, 2, 3} - {i, j})))
        assert shuffle4_class(b) == want
    assert a.random() == b.random()  # both streams consumed the same bits


def test_observation_permutation_matches_study_loop():
    rng = random.Random(3)
    labels = ["A", "B", "C"]
    data = []
    for _ in range(9):
        shift = rng.random()
        data.append([[rng.choice(labels) if rng.random() < 0.5 + 0.4 * shift * (k >= 2) else "A"
                      for _ in range(8)] for k in range(4)])
    scores = [observation_scores_ledger([dict(Counter(h)) for h in d]) for d in data]
    assert observation_permutation_p(scores, seed=12, reps=400) == \
        _reference_permutation_p(data, seed=12, reps=400)


def test_partition_zero_is_the_between_condition_distance():
    halves = [{"A": 5, "B": 3}, {"A": 8}, {"B": 6, "C": 2}, {"A": 1, "B": 7}]
    scores = observation_scores_ledger(halves)
    aware, clean = Counter(halves[0]) + Counter(halves[1]), Counter(halves[2]) + Counter(halves[3])
    legal = sorted(set(aware) | set(clean))
    assert scores[0] == ledger_stats.jsd_bits(ledger_stats.smoothed(dict(aware), legal),
                                              ledger_stats.smoothed(dict(clean), legal))
    forge = observation_scores_forge(halves)
    assert forge == pytest.approx(scores, abs=1e-12)
    summary = observation_summary([scores, forge])
    assert summary["n"] == 2 and summary["bar"] >= summary["median_within"]


def test_cluster_bootstraps_equal_statistics_mean_versions():
    rng = random.Random(11)
    pairs = [(f"c{rng.randrange(7)}", rng.uniform(-0.3, 0.4)) for _ in range(40)]
    office = cluster_bootstrap_office(pairs, seed=41, reps=500)
    assert (office["lo"], office["hi"]) == _reference_office(pairs, 41, 500)
    contracting = cluster_bootstrap_contracting(pairs, seed=21, reps=500)
    assert (contracting["lo"], contracting["hi"]) == _reference_contracting(pairs, 21, 500)


def test_forge_estimator_basics():
    legal = ["X", "Y", "Z"]
    p = forge_smoothed(["X", "X", "Y"], legal)
    assert sum(p.values()) == pytest.approx(1.0)
    q = forge_smoothed(["Z", "Z", "Y"], legal)
    assert forge_jsd_bits(p, q) == forge_jsd_bits(q, p) > 0
    assert forge_jsd_bits(p, p) == 0.0
    target = ["X"] * 8 + ["Y"] * 8
    full = [tuple(range(8))]
    direct = forge_excess_score_jackknife(["X"] * 8, ["X"] * 8, ["Y"] * 8, legal)
    assert forge_score_matched(["X"] * 8, target, legal, full, full) == direct
    with pytest.raises(ValueError):
        forge_smoothed(["W"], legal)
