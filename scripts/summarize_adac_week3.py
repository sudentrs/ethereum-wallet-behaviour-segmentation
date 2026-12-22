"""Verify Week 3 outputs and build the stability and network tables."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from adac_leakage_free_refit import digest
from adac_week3 import OUT, ROOT


def network_table(output):
    archive = ROOT / "results/year_end_2022_count_cohort/referee_extension"
    manifest = json.loads((archive / "network_manifest.json").read_text())
    for name, checksum in manifest["outputs"].items():
        if digest(archive / name) != checksum:
            raise ValueError(f"Archived network output hash mismatch: {name}")
    extension = pd.read_csv(archive / "network_extension_with_global_correction.csv")
    original = pd.read_csv(archive / "network_original_with_global_correction.csv")
    raw = np.r_[extension.p, original.p_raw]
    if (len(extension), len(original)) != (216, 84):
        raise ValueError("Incomplete archived Holm family")
    order = np.argsort(raw)
    adjusted = np.empty_like(raw)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(raw[order] * np.arange(300, 0, -1)))
    np.testing.assert_allclose(adjusted, np.r_[extension.p_holm_300, original.p_holm_300], atol=1e-12)
    source = pd.read_csv(archive / "network_all_tests.csv")
    keys = ["partition", "month", "variant", "null"]
    pd.testing.assert_frame_equal(
        extension[source.columns].sort_values(keys).reset_index(drop=True),
        source.sort_values(keys).reset_index(drop=True),
        check_dtype=False, atol=1e-12,
    )
    np.testing.assert_allclose(extension.excess, extension.observed - extension.null_mean, atol=1e-12)
    selected = extension.query("partition == 'annual_k3' and variant == 'nonself_events'").copy()
    assert len(selected) == 24 and selected.groupby("month")["null"].nunique().eq(2).all()
    selected.to_csv(output / "network_archived_k3_monthly.csv", index=False)
    return selected


def describe(values, thresholds):
    valid = values.dropna()
    assert valid.between(0, 1).all()
    return dict(valid=len(valid), undefined=int(values.isna().sum()), mean=valid.mean(),
                minimum=valid.min(), p05=valid.quantile(.05), median=valid.median(),
                p95=valid.quantile(.95), maximum=valid.max(), **{
                    name: int(op(valid, cutoff).sum()) for name, op, cutoff in thresholds
                })


def markdown_table(headers, rows):
    return "\n".join(
        "| " + " | ".join(map(str, row)) + " |"
        for row in [headers, ["---"] * len(headers), *rows]
    )


def write_report(output, jsummary, paired, network, differences):
    by_null = network.groupby("null")
    network_rows = [
        [name.replace("_", " "), f"{100 * group.excess.mean():+.2f}",
         f"{int((group.p_holm_300 < .05).sum())}/12"]
        for name, group in by_null
    ]
    k3 = jsummary.query("k == 3")
    qualified = paired[paired["mean"] >= .8]
    selection = (
        "No tested sample/K combination reaches the 0.80 mean paired prediction-strength benchmark."
        if qualified.empty else
        "Sample/K combinations reaching the 0.80 mean paired benchmark are "
        + ", ".join(f"{r.sample_seed}/K{r.k}" for r in qualified.itertuples(index=False)) + "."
    )
    retained = int((k3["mean"] >= .75).sum())
    lowest = k3.groupby("sample_seed")["mean"].min()
    k3_strength = paired.query("k == 3")["mean"]
    k3_ranks_first = paired.loc[paired.groupby("sample_seed")["mean"].idxmax(), "k"].eq(3).all()
    strength_finding = (
        f"K3 has the highest mean in all three samples, with scores of "
        f"{k3_strength.min():.3f}–{k3_strength.max():.3f}. " if k3_ranks_first else ""
    )
    sections = [
        "# Week 3 | Stability and network evidence",
        "Three 100,000-address samples were analysed using 100 bootstrap resamples and 100 half splits per sample and K. The samples come from the same cohort and share some addresses. The [protocol](PROTOCOL.md) describes scaling, fit settings, matching and the network null.",
        "## Cluster-wise recovery at K3",
        markdown_table(
            ["Sample", "Cluster", "Reference size", "Mean", "5th percentile", "Below 0.60", "At least 0.75"],
            [[r.sample_seed, r.cluster, r.reference_size, f"{r.mean:.3f}", f"{r.p05:.3f}",
              f"{r.below_060}/{r.valid}", f"{r.at_least_075}/{r.valid}"]
             for r in k3.itertuples(index=False)],
        ),
        f"{retained}/9 sample-specific K3 cluster means meet the 0.75 benchmark. The lowest cluster mean in each sample is "
        + ", ".join(f"{score:.3f} (sample {seed})" for seed, score in lowest.items())
        + ". The lower tails and repeat counts show how often individual clusters fall below the descriptive benchmarks. Cluster IDs are local to each fit.",
        "## Prediction strength across K2–K6",
        markdown_table(
            ["Sample", "K", "Mean paired score", "5th percentile", "95th percentile", "Pairs at least 0.80"],
            [[r.sample_seed, r.k, f"{r.mean:.3f}", f"{r.p05:.3f}", f"{r.p95:.3f}",
              f"{r.at_least_080}/{r.valid}"] for r in paired.itertuples(index=False)],
        ),
        strength_finding + selection + " Bootstrap overlap follows a full-sample reference cluster, while prediction strength evaluates the weakest independently fitted test cluster under a half-sample training model. These measures answer different questions about recovery and transfer.",
        "## Network association under the archived null",
        markdown_table(["Null", "Mean excess (percentage points)", "Months with Holm p < 0.05"], network_rows),
        "The archived non-self event comparison uses the same monthly samples for both nulls. Recalculation verified Holm adjustment across the 300 published test rows and recovered the monthly excess values. Support attenuates after activity stratification. The conditional interpretation rests on address-label exchangeability within the logarithmic bins.",
        "## Reproduction checks",
        f"The primary rerun was matched row by row to the archived bootstrap and forward split tables. Maximum absolute differences were {differences['jaccard']:.3g} for Jaccard and {differences['forward']:.3g} for forward prediction strength. Reverse scores and the two additional samples extend the earlier analysis. The full cluster-level table covers every K.",
        "![Prediction strength by sample](../../results/adac/week3_stability/prediction_strength.png)\n\n"
        "![Archived monthly network comparison](../../results/adac/week3_stability/network_archived_comparison.png)",
    ]
    docs = ROOT / "docs/adac_week3"
    (docs / "RESULTS.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    draft = [
        "# Week 3 research update",
        "The stability analysis covers K2–K6 in three 100,000-address samples, with 100 bootstrap draws and 100 half splits per setting. Both directions of each half split were scored.",
        f"At K3, {retained} of nine sample-specific cluster means met the 0.75 bootstrap benchmark. " + strength_finding + selection
        + " The paper can use these results to distinguish recovery of individual clusters from transfer of a complete partition across independently fitted halves.",
        "The activity-stratified network null now has an explicit address-level exchangeability assumption and a step-by-step permutation procedure. Recalculation of the archived Holm adjustment confirmed that annual K3 support on non-self events falls from eleven months under the unrestricted null to one month under activity stratification.",
        "The next stage is to restructure the manuscript around the validation protocol, build the stability figure and align the abstract and results with the completed analyses.",
    ]
    (docs / "WEEKLY_UPDATE_DRAFT.md").write_text("\n\n".join(draft) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=OUT)
    parser.add_argument("--network-only", action="store_true")
    args = parser.parse_args()
    output = args.output
    network = network_table(output)
    if args.network_only:
        print(network.groupby("null").agg(mean_excess=("excess", "mean"),
              supported=("p_holm_300", lambda p: int((p < .05).sum()))).to_string())
        return
    assert (output / "COMPLETE").exists()
    seeds = [74110, 74111, 74112]
    jaccard = pd.concat([pd.read_csv(output / f"jaccard_{s}.csv") for s in seeds], ignore_index=True)
    strength = pd.concat([pd.read_csv(output / f"prediction_strength_{s}.csv") for s in seeds], ignore_index=True)
    keys = ["sample_seed", "k", "replicate"]
    assert len(jaccard) == 6000 and not jaccard.duplicated(keys + ["cluster"]).any()
    assert len(strength) == 1500 and not strength.duplicated(keys).any()
    assert jaccard.groupby(keys).size().eq(jaccard.groupby(keys).size().index.get_level_values("k")).all()
    assert jaccard.groupby(keys).reference_size.sum().eq(100000).all()
    assert jaccard.groupby(keys).reference_members_observed.sum().eq(
        jaccard.groupby(keys).unique_bootstrap_size.first()).all()
    strength["paired_mean"] = (strength.forward + strength.reverse) / 2
    old = ROOT / "results/adac/stability_100_repeats"
    differences = {}
    for filename, new, key, col, prior in [
        ("bootstrap_jaccard.csv", jaccard, ["k", "replicate", "cluster"], "jaccard", "jaccard"),
        ("prediction_strength.csv", strength, ["k", "replicate"], "forward", "prediction_strength"),
    ]:
        current = new.query("sample_seed == 74110").set_index(key)[col].sort_index()
        archived = pd.read_csv(old / filename).set_index(key)[prior].sort_index()
        pd.testing.assert_index_equal(current.index, archived.index)
        differences[col] = float(np.max(np.abs(current - archived)))
    jsummary = pd.DataFrame([
        dict(sample_seed=s, k=k, cluster=c, reference_size=int(g.reference_size.iloc[0]),
             **describe(g.jaccard, [("below_060", np.less, .60), ("at_least_075", np.greater_equal, .75)]))
        for (s, k, c), g in jaccard.groupby(["sample_seed", "k", "cluster"])
    ])
    psummary = pd.DataFrame([
        dict(sample_seed=s, k=k, direction=direction,
             **describe(g[direction], [("at_least_080", np.greater_equal, .80)]))
        for (s, k), g in strength.groupby(["sample_seed", "k"])
        for direction in ["forward", "reverse", "paired_mean"]
    ])
    jsummary.to_csv(output / "jaccard_by_cluster.csv", index=False)
    psummary.to_csv(output / "prediction_strength_summary.csv", index=False)
    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    paired = psummary.query("direction == 'paired_mean'")
    for seed, group in paired.groupby("sample_seed"):
        ax.plot(group.k, group["mean"], marker="o", label=f"Sample {seed}")
    ax.axhline(.8, color="gray", linestyle="--", label="0.80 benchmark")
    ax.set(xlabel="Number of clusters K", ylabel="Mean paired prediction strength",
           xticks=range(2, 7), ylim=(0, 1))
    ax.legend(frameon=False)
    fig.savefig(output / "prediction_strength.png", dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    for null, group in network.groupby("null"):
        group = group.sort_values("month")
        ax.plot(range(1, 13), 100 * group.excess, marker="o", label=null.replace("_", " "))
    ax.axhline(0, color="gray", linewidth=.8)
    ax.set(xlabel="Month in 2022", ylabel="Excess same-label events (percentage points)", xticks=range(1, 13))
    ax.legend(frameon=False)
    fig.savefig(output / "network_archived_comparison.png", dpi=170)
    plt.close(fig)
    (output / "verification.json").write_text(json.dumps(dict(
        bootstrap_scores=len(jaccard), split_pairs=len(strength), archived_max_abs_difference=differences,
        archived_network_hashes_checked=True, archived_holm_300_recalculated=True,
    ), indent=2) + "\n")
    write_report(output, jsummary, paired, network, differences)
    print(jsummary.query("k == 3").to_string(index=False))
    print(paired.to_string(index=False))
    print(differences)


if __name__ == "__main__":
    main()
