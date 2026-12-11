import csv

from pathlib import Path
from datetime import datetime


RESULTS_DIR = Path(__file__).resolve().parent / "results"


def find_latest_report(mode):
    files = list(
        RESULTS_DIR.glob(f"response_time_{mode}_*.csv")
    )

    if not files:
        raise FileNotFoundError(
            f"Performance report not found: {mode}"
        )

    return max(files, key=lambda file: file.name)


def load_report(file_path):
    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def calculate_overhead(baseline, secured):
    if baseline <= 0:
        raise ValueError("Invalid baseline response time.")

    return ((secured - baseline) / baseline) * 100


def generate_report(results):
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    file_path = RESULTS_DIR / (
        f"performance_comparison_{timestamp}.csv"
    )

    with open(
        file_path,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    print("=" * 90)
    print("PERFORMANCE COMPARISON REPORT GENERATED")
    print(f"Total Data : {len(results)}")
    print(f"File       : {file_path}")
    print("=" * 90)


def main():
    print("=" * 90)
    print("SECUREDATA PERFORMANCE OVERHEAD ANALYSIS")
    print("=" * 90)

    baseline_file = find_latest_report("vulnerable")
    secured_file = find_latest_report("secured")

    baseline = load_report(baseline_file)
    secured = load_report(secured_file)

    print(f"Baseline report : {baseline_file.name}")
    print(f"Secured report  : {secured_file.name}")

    baseline_map = {
        row["test_id"]: row for row in baseline
    }

    secured_map = {
        row["test_id"]: row for row in secured
    }

    expected_ids = {
        "PT-04A", "PT-04B", "PT-04C",
        "PT-04D", "PT-04E", "PT-04F"
    }

    # Validasi kesesuaian test case
    if (
        baseline_map.keys() != expected_ids
        or secured_map.keys() != expected_ids
        or len(baseline) != 6
        or len(secured) != 6
    ):
        raise ValueError("Test case sets do not match.")

    results = []

    print("-" * 90)

    print(
        f"{'Test ID':<10}"
        f"{'Description':<20}"
        f"{'Baseline':>12}"
        f"{'Secured':>12}"
        f"{'Delta':>12}"
        f"{'Overhead':>14}"
    )

    print("-" * 90)

    for test_id in sorted(baseline_map):

        before = baseline_map[test_id]
        after = secured_map[test_id]

        # Validasi konfigurasi pengujian
        for field in [
            "endpoint",
            "method",
            "iterations",
            "expected_status",
            "actual_status"
        ]:
            if before[field] != after[field]:
                raise ValueError(
                    f"Inconsistent {field}: {test_id}"
                )

        if (
            before["application_mode"] != "vulnerable"
            or after["application_mode"] != "secured"
            or before["actual_status"] != before["expected_status"]
            or after["actual_status"] != after["expected_status"]
        ):
            raise ValueError(
                f"Invalid test result: {test_id}"
            )

        baseline_mean = float(before["mean_ms"])
        secured_mean = float(after["mean_ms"])

        baseline_p95 = float(before["p95_ms"])
        secured_p95 = float(after["p95_ms"])

        delta = secured_mean - baseline_mean

        overhead = calculate_overhead(
            baseline_mean,
            secured_mean
        )

        p95_delta = secured_p95 - baseline_p95

        if delta > 0:
            evaluation = "INCREASED"
        elif delta < 0:
            evaluation = "DECREASED"
        else:
            evaluation = "UNCHANGED"

        result = {
            "test_id": test_id,
            "description": before["description"],
            "endpoint": before["endpoint"],
            "iterations": before["iterations"],
            "baseline_mean_ms": round(baseline_mean, 6),
            "secured_mean_ms": round(secured_mean, 6),
            "delta_mean_ms": round(delta, 6),
            "overhead_percent": round(overhead, 4),
            "baseline_p95_ms": round(baseline_p95, 6),
            "secured_p95_ms": round(secured_p95, 6),
            "delta_p95_ms": round(p95_delta, 6),
            "evaluation": evaluation
        }

        results.append(result)

        print(
            f"{test_id:<10}"
            f"{before['description']:<20}"
            f"{baseline_mean:>12.6f}"
            f"{secured_mean:>12.6f}"
            f"{delta:>12.6f}"
            f"{overhead:>13.2f}%"
        )

    print("=" * 90)
    print("P95 RESPONSE TIME COMPARISON")
    print("=" * 90)

    print(
        f"{'Test ID':<12}"
        f"{'Baseline P95':>18}"
        f"{'Secured P95':>18}"
        f"{'Delta P95':>18}"
    )

    for result in results:
        print(
            f"{result['test_id']:<12}"
            f"{result['baseline_p95_ms']:>18.6f}"
            f"{result['secured_p95_ms']:>18.6f}"
            f"{result['delta_p95_ms']:>18.6f}"
        )

    print("=" * 90)
    print("PERFORMANCE SUMMARY")
    print("=" * 90)

    increased = sum(
        row["evaluation"] == "INCREASED"
        for row in results
    )

    decreased = sum(
        row["evaluation"] == "DECREASED"
        for row in results
    )

    unchanged = sum(
        row["evaluation"] == "UNCHANGED"
        for row in results
    )

    print(f"Total Test Cases       : {len(results)}")
    print(f"Increased Response Time: {increased}")
    print(f"Decreased Response Time: {decreased}")
    print(f"Unchanged Response Time: {unchanged}")

    max_overhead = max(
        results,
        key=lambda row: row["overhead_percent"]
    )

    print(
        f"Highest Overhead       : "
        f"{max_overhead['description']} "
        f"({max_overhead['overhead_percent']:.2f}%)"
    )

    generate_report(results)


if __name__ == "__main__":
    main()