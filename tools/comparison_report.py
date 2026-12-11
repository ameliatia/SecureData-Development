import csv
from pathlib import Path
from datetime import datetime

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def find_latest_report(mode):
    files = list(
        RESULTS_DIR.glob(f"security_test_{mode}_*.csv")
    )

    if not files:
        raise FileNotFoundError(
            f"Report not found: {mode}"
        )

    return max(files, key=lambda file: file.stat().st_mtime)


def load_report(file_path):
    with open(
        file_path,
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def calculate_summary(results):
    total = len(results)

    passed = sum(
        row["result"] == "PASS" for row in results
    )

    failed = sum(
        row["result"] == "FAIL" for row in results
    )

    success_rate = (passed / total * 100) if total else 0

    average_time = (
        sum(float(row["response_time_ms"]) for row in results)
        / total
        if total else 0
    )

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "success_rate": success_rate,
        "average_time": average_time
    }


def main():
    print("=" * 65)
    print("SECUREDATA BEFORE-AFTER COMPARISON")
    print("=" * 65)

    baseline_file = find_latest_report(
        "baseline_flask_test"
    )

    secured_file = find_latest_report(
        "secured_flask_test"
    )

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

    if (
        not baseline
        or len(baseline_map) != len(baseline)
        or len(secured_map) != len(secured)
        or baseline_map.keys() != secured_map.keys()
    ):
        raise ValueError("Test case sets do not match.")

    comparison = []

    print("-" * 65)
    print(
        f"{'Test ID':<10}"
        f"{'Baseline':<15}"
        f"{'Secured':<15}"
        f"{'Evaluation':<20}"
    )
    print("-" * 65)

    for test_id in sorted(baseline_map):
        before = baseline_map[test_id]
        after = secured_map[test_id]

        if (
            before["expected_status"] != after["expected_status"]
            or before["endpoint"] != after["endpoint"]
        ):
            raise ValueError(
                f"Inconsistent test case: {test_id}"
            )

        if before["result"] == "FAIL" and after["result"] == "PASS":
            evaluation = "IMPROVED"
        elif before["result"] == "PASS" and after["result"] == "FAIL":
            evaluation = "REGRESSION"
        elif after["result"] == "PASS":
            evaluation = "MAINTAINED"
        else:
            evaluation = "UNRESOLVED"

        print(
            f"{test_id:<10}"
            f"{before['result']:<15}"
            f"{after['result']:<15}"
            f"{evaluation:<20}"
        )

        comparison.append({
            "test_id": test_id,
            "description": before["description"],
            "expected_status": before["expected_status"],
            "baseline_status": before["actual_status"],
            "secured_status": after["actual_status"],
            "baseline_result": before["result"],
            "secured_result": after["result"],
            "baseline_time_ms": before["response_time_ms"],
            "secured_time_ms": after["response_time_ms"],
            "evaluation": evaluation
        })

    before_summary = calculate_summary(baseline)
    after_summary = calculate_summary(secured)

    improvement = (
        after_summary["success_rate"]
        - before_summary["success_rate"]
    )

    print("=" * 65)
    print("COMPARISON SUMMARY")
    print("=" * 65)

    print(
        f"{'Metric':<25}"
        f"{'Baseline':<18}"
        f"{'Secured':<18}"
    )

    for key in ["total", "passed", "failed"]:
        print(
            f"{key.title():<25}"
            f"{before_summary[key]:<18}"
            f"{after_summary[key]:<18}"
        )

    print(
        f"{'Success Rate (%)':<25}"
        f"{before_summary['success_rate']:<18.2f}"
        f"{after_summary['success_rate']:<18.2f}"
    )

    print(
        f"{'Average Time (ms)':<25}"
        f"{before_summary['average_time']:<18.2f}"
        f"{after_summary['average_time']:<18.2f}"
    )

    print(
        f"\nSecurity Improvement: "
        f"{improvement:.2f} percentage points"
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_file = (
        RESULTS_DIR / f"comparison_report_{timestamp}.csv"
    )

    with open(
        output_file,
        mode="w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(comparison[0].keys())
        )

        writer.writeheader()
        writer.writerows(comparison)

    print("=" * 65)
    print("COMPARISON REPORT GENERATED")
    print(f"File: {output_file}")
    print("=" * 65)


if __name__ == "__main__":
    main()