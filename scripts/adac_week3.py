"""Run Week 3 stability checks on the verified Week 1 feature matrix."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import digest
from adac_stability_experiments import model, prediction_strength
from adac_week1_refit import index_hash

ROOT = Path(__file__).resolve().parents[1]
WEEK1 = ROOT / "results/adac/week1_leakage_free_20261212"
OUT = ROOT / "results/adac/week3_stability"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--sample-seed", type=int, choices=[74110, 74111, 74112],
                        help="Run one sample in its own output directory.")
    args = parser.parse_args()
    audit = json.loads((WEEK1 / "input_audit.json").read_text())
    matrix = WEEK1 / "local_cache/transformed_features.npy"
    if digest(matrix) != audit["matrix_sha256"] or sklearn.__version__ != "1.8.0":
        raise ValueError("Run with the verified Week 1 matrix and scikit-learn 1.8.0")
    data = np.load(matrix, mmap_mode="r")
    args.output.mkdir(parents=True, exist_ok=False)
    samples = {
        seed: np.random.default_rng(seed).choice(len(data), 100_000, replace=False)
        for seed in (74110, 74111, 74112)
    }
    settings = {
        "matrix_sha256": audit["matrix_sha256"], "features": audit["features"],
        "sklearn": sklearn.__version__, "repeats_per_sample_and_k": 100,
        "requested_samples": [args.sample_seed] if args.sample_seed else list(samples),
        "sample_index_hashes": {str(seed): index_hash(ids) for seed, ids in samples.items()},
        "sample_overlap": {
            f"{a}/{b}": int(np.intersect1d(samples[a], samples[b]).size)
            for a, b in ((74110, 74111), (74110, 74112), (74111, 74112))
        },
    }
    (args.output / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
    with threadpool_limits(limits=3):
        for seed, indices in samples.items():
            if args.sample_seed is not None and seed != args.sample_seed:
                continue
            x = data[indices]
            scaled = RobustScaler().fit_transform(x)
            jaccard_rows, strength_rows = [], []
            for k in range(2, 7):
                ref = model(k, 492).fit_predict(scaled)
                sizes = np.bincount(ref, minlength=k)
                for rep in range(100):
                    rng = np.random.default_rng(75000 + rep)
                    boot = rng.integers(0, len(x), size=len(x))
                    unique = np.unique(boot)
                    scaler = RobustScaler().fit(x[boot])
                    fitted = model(k, 492).fit(scaler.transform(x[boot]))
                    assigned = fitted.predict(scaler.transform(x[unique]))
                    counts = np.bincount(k * ref[unique] + assigned, minlength=k*k).reshape(k, k)
                    union = counts.sum(axis=1)[:, None] + counts.sum(axis=0) - counts
                    overlaps = np.divide(counts, union, out=np.zeros((k, k)), where=union > 0)
                    for c in range(k):
                        jaccard_rows.append({
                            "sample_seed": seed, "k": k, "replicate": rep, "cluster": c,
                            "reference_size": int(sizes[c]), "unique_bootstrap_size": len(unique),
                            "reference_members_observed": int(counts[c].sum()),
                            "jaccard": float(overlaps[c].max()) if counts[c].sum() else np.nan,
                        })
                    train, test = np.array_split(rng.permutation(len(x)), 2)
                    train_scaler = RobustScaler().fit(x[train])
                    test_scaler = RobustScaler().fit(x[test])
                    train_z = train_scaler.transform(x[train])
                    test_z = test_scaler.transform(x[test])
                    train_model = model(k, 492).fit(train_z)
                    test_model = model(k, 492).fit(test_z)
                    forward = prediction_strength(
                        test_model.predict(test_z), train_model.predict(train_scaler.transform(x[test])), k
                    )
                    reverse = prediction_strength(
                        train_model.predict(train_z), test_model.predict(test_scaler.transform(x[train])), k
                    )
                    strength_rows.append(dict(sample_seed=seed, k=k, replicate=rep,
                                              forward=forward, reverse=reverse))
                print(f"Sample {seed}, K{k}: 100 bootstrap and split repeats complete", flush=True)
            pd.DataFrame(jaccard_rows).to_csv(args.output / f"jaccard_{seed}.csv", index=False)
            pd.DataFrame(strength_rows).to_csv(args.output / f"prediction_strength_{seed}.csv", index=False)
    (args.output / "COMPLETE").write_text("Requested sample runs complete.\n")


if __name__ == "__main__":
    main()
