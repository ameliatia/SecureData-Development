import csv
from pathlib import Path
from datetime import datetime


RESULTS_DIR = Path(__file__).resolve().parent / "results"


def generate_report(results, mode="secured"):

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    filename = f"security_test_{mode}_{timestamp}.csv"

    filepath = RESULTS_DIR / filename

    fieldnames = [
        "test_id",
        "description",
        "endpoint",
        "expected_status",
        "actual_status",
        "response_time_ms",
        "result"
    ]

    with open(
        filepath,
        mode="w",
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 60)
    print("CSV REPORT GENERATED")
    print("=" * 60)
    print(f"Mode       : {mode.upper()}")
    print(f"Total Data : {len(results)}")
    print(f"File       : {filepath}")

    return filepath