"""Audit reported IRFP tables from the manuscript's available aggregate data."""

import argparse
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CENT = Decimal("0.01")
CLASSIFIERS = ("openai_clip_pct", "openclip_pct", "metaclip_pct", "eva_clip_pct")


def read_rows(filename):
    with (RESULTS / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_manifest(paper):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    files = manifest["files"]
    for name, expected in files.items():
        path = (ROOT / name).resolve()
        require(path.is_relative_to(ROOT) and path.is_file(), f"Manifest file missing or invalid: {name}")
        require(sha256(path.read_bytes()).hexdigest() == expected, f"SHA-256 mismatch: {name}")
    print(f"Manifest: all {len(files)} file hashes verified.")
    if paper is not None:
        require(paper.is_file(), f"Cannot open the manuscript: {paper}")
        require(sha256(paper.read_bytes()).hexdigest() == manifest["paper_sha256"], "Manuscript PDF SHA-256 mismatch.")
        print("The supplied manuscript PDF matches the manifest.")

def rounded(value, unit=CENT):
    return value.quantize(unit, rounding=ROUND_HALF_UP)


def percent(count, denominator):
    return Decimal(100 * count) / denominator


def recover_count(value, denominator):
    # A printed rate with two decimals uniquely identifies the count for these sample sizes.
    possible = [count for count in range(denominator + 1)
                if rounded(percent(count, denominator)) == value]
    require(len(possible) == 1, f"Cannot recover a unique count for {value}% of {denominator}")
    return possible[0]


def check_classification():
    rows = read_rows("table1_classification.csv")
    clean = next(row for row in rows if row["method"] == "Clean")
    clean_correct = [recover_count(Decimal(clean[field]), 300) for field in CLASSIFIERS]
    for row in rows:
        denoms = [300] * len(CLASSIFIERS) if row is clean else clean_correct
        rates = [percent(recover_count(Decimal(row[field]), n), n)
                 for field, n in zip(CLASSIFIERS, denoms, strict=True)]
        actual_avg = rounded(sum(rates) / len(rates))
        require(actual_avg == Decimal(row["macro_average_pct"]), f"Table I macro-average for {row['method']}")
    values = {row["method"]: row["macro_average_pct"] for row in rows}
    print(f"Table I: {len(rows)} macro-averages pass. IRFP {values['IRFP']}%, adapted AdvHaze {values['Adapted AdvHaze']}%.")


def transfer_index(filename):
    rows = read_rows(filename)
    values = {(row["target"], row["condition"]): row for row in rows}
    require(len(values) == len(rows) == 42, f"Expected six targets and an average in {filename}")
    targets = sorted({target for target, _ in values} - {"Average"})
    conditions = [condition for target, condition in values if target == "Average"]
    return values, targets, conditions


def check_captioning():
    values, targets, conditions = transfer_index("table2_captioning.csv")
    for condition in conditions:
        scores = [Decimal(values[t, condition]["score"]) for t in targets]
        avg = values["Average", condition]
        require(abs(sum(scores) / len(scores) - Decimal(avg["score"])) <= CENT, f"Table II mean for {condition}")
        if condition == "Clean":
            continue
        drops = [Decimal(values[t, condition]["drop_from_clean"]) for t in targets]
        for target, score, drop in zip(targets, scores, drops, strict=True):
            displayed_delta = Decimal(values[target, "Clean"]["score"]) - score
            require(abs(displayed_delta - drop) <= CENT, f"Table II drop for {target}, {condition}")
        require(abs(sum(drops) / len(drops) - Decimal(avg["drop_from_clean"])) <= CENT, f"Table II average drop for {condition}")
    print("Table II: reported means and drops agree within the 0.01-point display rounding tolerance.")


def check_vqa():
    values, targets, conditions = transfer_index("table3_vqa_semantic.csv")
    counts = {key: recover_count(Decimal(row["score"]), 300) for key, row in values.items() if key[0] != "Average"}
    total = len(targets) * 300
    pooled = {condition: sum(counts[t, condition] for t in targets) for condition in conditions}
    for condition in conditions:
        row = values["Average", condition]
        require(rounded(percent(pooled[condition], total)) == Decimal(row["score"]), f"Table III average for {condition}")
        if condition == "Clean":
            continue
        require(rounded(percent(pooled["Clean"] - pooled[condition], total)) == Decimal(row["drop_from_clean"]),
                f"Table III average drop for {condition}")
        for target in targets:
            expected = rounded(percent(counts[target, "Clean"] - counts[target, condition], 300))
            require(expected == Decimal(values[target, condition]["drop_from_clean"]), f"Table III drop for {target}, {condition}")

    strict = read_rows("table3_vqa_strict.csv")
    strict_clean = int(next(row["correct"] for row in strict if row["condition"] == "Clean"))
    for row in strict:
        count, n = int(row["correct"]), int(row["total"])
        require(rounded(percent(count, n)) == Decimal(row["score"]), f"Strict VQA score for {row['condition']}")
        if row["drop_from_clean"]:
            require(rounded(percent(strict_clean - count, n)) == Decimal(row["drop_from_clean"]),
                    f"Strict VQA drop for {row['condition']}")
    print(f"Table III: semantic scores imply {pooled['Clean']} clean and {pooled['IRFP']} IRFP correct/{total}. Strict aggregates pass.")


def mcnemar_exact(a, b):
    n = a + b
    numerator = 2 * sum(comb(n, k) for k in range(min(a, b) + 1))
    return min(Fraction(1), Fraction(numerator, 2 ** n))


def check_ablation():
    rows = read_rows("table4_ablation.csv")
    full = next(row for row in rows if row["variant"] == "Full IRFP")
    full_wins = recover_count(Decimal(full["asr_pct"]), 191)
    p_rows = []
    for row in rows:
        if row is full:
            continue
        a, b = int(row["full_only"]), int(row["variant_only"])
        require(rounded(percent(full_wins - a + b, 191)) == Decimal(row["asr_pct"]), f"Table IV ASR for {row['variant']}")
        p_rows.append((mcnemar_exact(a, b), row))

    running_max = Fraction(0)
    for rank, (p, row) in enumerate(sorted(p_rows, key=lambda item: item[0])):
        running_max = max(running_max, min(Fraction(1), (len(p_rows) - rank) * p))
        raw = rounded(Decimal(p.numerator) / p.denominator, Decimal("0.0001"))
        adjusted = rounded(Decimal(running_max.numerator) / running_max.denominator, Decimal("0.0001"))
        require(raw == Decimal(row["p_raw"]) and adjusted == Decimal(row["p_holm"]),
                f"Table IV McNemar or Holm value for {row['variant']}")
    print(f"Table IV: six exact tests, Holm adjustments, and paired ASRs pass. Full IRFP is {full_wins}/191.")


def check_fidelity_and_sensor_summary():
    fidelity = read_rows("fig3_fidelity.csv")
    require(len({row["method"] for row in fidelity}) == len(fidelity) == 7, "Figure 3 method labels")
    require(all(row["n_images"] == "191" for row in fidelity), "Figure 3 population")
    require(all(0 <= Decimal(row["ssim_mean"]) <= 1 and Decimal(row["lpips_mean"]) >= 0 for row in fidelity),
            "Figure 3 value domains")
    sensor = read_rows("dsert_roll_pooled_counts.csv")
    clean = next(row for row in sensor if row["metric"] == "accuracy")
    rates = {}
    for row in sensor:
        count, n = int(row["count"]), int(row["denominator"])
        require(0 <= count <= n and n > 0, f"Invalid DSERT-RoLL count for {row['method']}")
        if row["metric"] == "asr":
            require(n == int(clean["count"]), f"ASR denominator for {row['method']}")
        rates[row["method"]] = rounded(percent(count, n))
    intervals = read_rows("reported_intervals.csv")
    reported = next(row for row in intervals if row["estimate_name"] == "DSERT-RoLL pooled ASR")
    require(Decimal(reported["point_estimate"]) == rates["IRFP"], "DSERT-RoLL point estimate")
    print(f"Figure 3: aggregate data pass domain checks. DSERT-RoLL pooled IRFP ASR recomputes to {rates['IRFP']}%.")
    print("Confidence intervals are recorded estimates. Independent recomputation requires the underlying paired records.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-files", action="store_true", help="verify the package hashes in manifest.json")
    parser.add_argument("--paper", type=Path, help="verify the companion manuscript PDF and package hashes")
    args = parser.parse_args()
    if args.verify_files or args.paper is not None:
        check_manifest(args.paper)
    check_classification()
    check_captioning()
    check_vqa()
    check_ablation()
    check_fidelity_and_sensor_summary()


if __name__ == "__main__":
    main()
