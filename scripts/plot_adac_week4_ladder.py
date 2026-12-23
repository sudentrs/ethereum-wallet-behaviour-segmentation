"""Build the K3 stability ladder from the committed analysis tables."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ADAC = "results/adac/"
ANNUAL = "results/year_end_2022_count_cohort/annual/"
OUTPUT = ROOT / ADAC / "week4_protocol"


def read(path):
    return pd.read_csv(ROOT / path)


def main():
    seed_path = ANNUAL + "annual_seed_stability.csv"
    subset_path = ADAC + "week1_leakage_free_20261212/subset_refit_ari.csv"
    lloyd_path = ADAC + "k3_lloyd_20261215/comparison_runs.csv"
    feature_path = ANNUAL + "k3_feature_holdout_sensitivity.csv"
    bootstrap_path = ADAC + "week3_lloyd_matched/all_paired_jaccard.csv"
    seeds = read(seed_path).query("k == 3")
    subsets = read(subset_path).query("split == 0 and k == 3")
    lloyd = read(lloyd_path)
    features = read(feature_path)
    bootstrap = (read(bootstrap_path).query("k == 3")
                 .groupby(["sample_seed", "minibatch_cluster", "lloyd_cluster"])
                 .agg(minibatch_jaccard=("minibatch_jaccard", "mean"),
                      lloyd_jaccard=("lloyd_jaccard", "mean"), draws=("replicate", "size"))
                 .reset_index())
    assert bootstrap.draws.eq(100).all()
    subset_100k = subsets.query("scheme == '100k'")
    subset_80 = subsets.query("scheme == '80pct'")
    assert lloyd.evaluation_hash.nunique() == 1
    assert set(lloyd.evaluation_hash) == set(subset_100k.evaluation_indices_sha256)
    assert set(lloyd.train_hash) == set(subset_100k.training_indices_sha256)
    assert lloyd.optimizer_seed.nunique() == 3
    rows = []

    def add(panel, layer, label, source, column, frame, identifiers, expected):
        assert len(frame) == expected and frame[column].notna().all()
        assert not frame.duplicated(identifiers).any()
        for _, row in frame.iterrows():
            observation = "/".join(str(row[key]) for key in identifiers)
            rows.append(dict(panel=panel, layer=layer, series=label, observation=observation,
                             metric="ARI" if panel == "A" else "Jaccard", value=row[column],
                             source=source, source_column=column))

    pair = ["replicate", "optimizer_seed"]
    cluster = ["sample_seed", "minibatch_cluster", "lloyd_cluster"]
    add("A", 1, "Annual seed pairs", seed_path, "ari", seeds, ["seed_a", "seed_b"], 3)
    add("A", 2, "MiniBatch 100k", subset_path, "ari", subset_100k, ["replicate"], 30)
    add("A", 2, "MiniBatch 80%", subset_path, "ari", subset_80, ["replicate"], 20)
    add("A", 2, "Lloyd 100k", lloyd_path, "ari_lloyd_reference", lloyd, pair, 90)
    add("A", 3, "Feature family removed", feature_path, "ari_vs_full_k3", features,
        ["removed_family"], 3)
    add("A", 4, "MiniBatch vs Lloyd", lloyd_path, "ari_minibatch_vs_lloyd", lloyd, pair, 90)
    add("B", 2, "MiniBatch bootstrap", bootstrap_path, "minibatch_jaccard", bootstrap, cluster, 9)
    add("B", 2, "Lloyd bootstrap", bootstrap_path, "lloyd_jaccard", bootstrap, cluster, 9)

    values = pd.DataFrame(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    values.to_csv(OUTPUT / "stability_ladder_values.csv", index=False)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "pdf.fonttype": 42})
    fig, axes = plt.subplots(2, 1, figsize=(9.2, 6.2), layout="constrained",
                            gridspec_kw={"height_ratios": [3, 1.2]})
    fig.suptitle("Stability ladder for Ethereum K3", fontweight="bold", x=.02, ha="left")
    colors = {1: "#426581", 2: "#186e71", 3: "#965520", 4: "#695487"}
    rng = np.random.default_rng(492)
    for panel, ax in zip(("A", "B"), axes):
        labels = []
        for y, (label, group) in enumerate(values[values.panel == panel].groupby("series", sort=False)):
            scores = group.value.to_numpy()
            layer = int(group.layer.iloc[0])
            lo, hi = scores.min(), scores.max()
            ax.hlines(y, lo, hi, color=colors[layer], linewidth=1.2, alpha=.65)
            jitter = rng.uniform(-.15, .15, len(scores)) if len(scores) > 3 else np.zeros(len(scores))
            ax.scatter(scores, y + jitter, s=15, color=colors[layer], alpha=.65, zorder=3, linewidths=0)
            ax.text(1.025, y, f"{lo:.3f} to {hi:.3f}", va="center", fontsize=9)
            numbered_label = f"{layer}  {label}" if panel == "A" else label
            labels.append(f"{numbered_label}  (n={len(scores)})")
        ax.set_yticks(range(len(labels)), labels)
        ax.set_ylim(len(labels) - .55, -.55)
        ax.set_xlim(-.025, 1.19)
        ax.set_xticks(np.arange(0, 1.01, .2))
        ax.spines["bottom"].set_bounds(0, 1)
        ax.grid(axis="x", color="#dce3e8")
        ax.tick_params(axis="y", length=0)
        ax.set_title("A  Partition agreement (ARI)" if panel == "A" else
                     "B  Cluster recovery (mean bootstrap Jaccard)", loc="left", fontweight="bold")
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUTPUT / f"stability_ladder.{ext}", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
