import csv
import math
import statistics

from time import perf_counter_ns
from pathlib import Path
from datetime import datetime

from crypto_utils import (
    encrypt_data,
    decrypt_data,
    generate_email_index
)


# Konfigurasi pengujian
ITERATIONS = 1000
WARMUP = 10

RESULTS_DIR = Path(__file__).resolve().parent / "results"

# Dataset sintetis
TEST_DATA = {
    "name": "Andi Pratama",
    "email": "andi@securedata.test",
    "phone": "080000000002"
}


def benchmark(function, value):
    execution_times = []

    # Warm-up
    for _ in range(WARMUP):
        function(value)

    # Pengukuran waktu eksekusi
    for _ in range(ITERATIONS):
        start = perf_counter_ns()

        function(value)

        end = perf_counter_ns()

        elapsed_ms = (end - start) / 1_000_000

        execution_times.append(elapsed_ms)

    return execution_times


def calculate_statistics(times):
    sorted_times = sorted(times)

    p95_index = math.ceil(0.95 * len(sorted_times)) - 1

    return {
        "min_ms": round(min(times), 6),
        "max_ms": round(max(times), 6),
        "mean_ms": round(statistics.mean(times), 6),
        "median_ms": round(statistics.median(times), 6),
        "std_dev_ms": round(statistics.stdev(times), 6),
        "p95_ms": round(sorted_times[p95_index], 6)
    }


def run_test(test_id, operation, field, function, value):
    times = benchmark(function, value)

    stats = calculate_statistics(times)

    result = {
        "test_id": test_id,
        "operation": operation,
        "field": field,
        "iterations": ITERATIONS,
        **stats
    }

    print("-" * 60)
    print(f"Test ID       : {test_id}")
    print(f"Operation     : {operation}")
    print(f"Data Field    : {field}")
    print(f"Iterations    : {ITERATIONS}")
    print(f"Minimum       : {stats['min_ms']:.6f} ms")
    print(f"Maximum       : {stats['max_ms']:.6f} ms")
    print(f"Mean          : {stats['mean_ms']:.6f} ms")
    print(f"Median        : {stats['median_ms']:.6f} ms")
    print(f"Std Deviation : {stats['std_dev_ms']:.6f} ms")
    print(f"P95           : {stats['p95_ms']:.6f} ms")

    return result


def generate_performance_report(results):
    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    file_path = (
        RESULTS_DIR /
        f"crypto_performance_{timestamp}.csv"
    )

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    print("=" * 60)
    print("PERFORMANCE REPORT GENERATED")
    print(f"Total Data : {len(results)}")
    print(f"File       : {file_path}")
    print("=" * 60)


def main():
    print("=" * 60)
    print("SECUREDATA CRYPTOGRAPHIC PERFORMANCE TESTING")
    print("=" * 60)

    print(f"Iterations per test : {ITERATIONS}")
    print(f"Warm-up per test    : {WARMUP}")

    results = []

    # Persiapan ciphertext untuk pengujian dekripsi
    encrypted_data = {
        field: encrypt_data(value)
        for field, value in TEST_DATA.items()
    }

    # Verifikasi hasil sebelum benchmark
    for field, value in TEST_DATA.items():
        if decrypt_data(encrypted_data[field]) != value:
            raise ValueError(
                f"Cryptographic validation failed: {field}"
            )

    print("Cryptographic validation: SUCCESS")

    # PT-01: Encryption Performance
    for suffix, field in zip(
        ["A", "B", "C"],
        TEST_DATA.keys()
    ):
        results.append(
            run_test(
                f"PT-01{suffix}",
                "AES-256-GCM Encryption",
                field,
                encrypt_data,
                TEST_DATA[field]
            )
        )

    # PT-02: Decryption Performance
    for suffix, field in zip(
        ["A", "B", "C"],
        TEST_DATA.keys()
    ):
        results.append(
            run_test(
                f"PT-02{suffix}",
                "AES-256-GCM Decryption",
                field,
                decrypt_data,
                encrypted_data[field]
            )
        )

    # PT-03: Blind Index Performance
    results.append(
        run_test(
            "PT-03A",
            "HMAC-SHA256 Blind Index",
            "email",
            generate_email_index,
            TEST_DATA["email"]
        )
    )

    # Ringkasan pengujian
    print("=" * 60)
    print("CRYPTOGRAPHIC PERFORMANCE SUMMARY")
    print("=" * 60)

    print(f"Total Test Cases : {len(results)}")
    print(
        f"Total Iterations : "
        f"{len(results) * ITERATIONS}"
    )

    print("-" * 60)

    print(
        f"{'Test ID':<12}"
        f"{'Field':<12}"
        f"{'Mean (ms)':<18}"
        f"{'P95 (ms)':<15}"
    )

    for result in results:
        print(
            f"{result['test_id']:<12}"
            f"{result['field']:<12}"
            f"{result['mean_ms']:<18.6f}"
            f"{result['p95_ms']:<15.6f}"
        )

    generate_performance_report(results)


if __name__ == "__main__":
    main()