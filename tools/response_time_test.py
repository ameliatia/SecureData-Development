import csv
import math
import statistics

from getpass import getpass
from pathlib import Path
from datetime import datetime
from time import perf_counter_ns

from app import app, APP_MODE, DB_PATH


ITERATIONS = 100
WARMUP = 10

RESULTS_DIR = Path(__file__).resolve().parent / "results"

EMAIL = "andi@securedata.test"

TEST_CASES = [
    ("PT-04A", "Home", "/", "GET", 200, False),
    ("PT-04B", "Login", "/login", "POST", 302, False),
    ("PT-04C", "Dashboard", "/dashboard", "GET", 200, True),
    ("PT-04D", "Profile", "/profile", "GET", 200, True),
    ("PT-04E", "Own User Detail", "/user/2", "GET", 200, True),
    ("PT-04F", "User List", "/users", "GET", 200, True)
]


def calculate_statistics(times):
    sorted_times = sorted(times)

    p95_index = math.ceil(
        0.95 * len(sorted_times)
    ) - 1

    return {
        "min_ms": round(min(times), 6),
        "max_ms": round(max(times), 6),
        "mean_ms": round(statistics.mean(times), 6),
        "median_ms": round(statistics.median(times), 6),
        "std_dev_ms": round(statistics.stdev(times), 6),
        "p95_ms": round(sorted_times[p95_index], 6)
    }


def validate_login(client, response):
    with client.session_transaction() as session:
        valid = (
            response.status_code == 302
            and session.get("user_id") == 2
            and session.get("role") == "user"
        )

    if not valid:
        raise RuntimeError("Authentication failed.")


def authenticate(client, password):
    response = client.post(
        "/login",
        data={
            "email": EMAIL,
            "password": password
        },
        follow_redirects=False
    )

    validate_login(client, response)


def run_test(test_case, password):
    (
        test_id,
        description,
        endpoint,
        method,
        expected_status,
        authenticated
    ) = test_case

    client = app.test_client()

    if authenticated:
        authenticate(client, password)

    execution_times = []

    for i in range(WARMUP + ITERATIONS):

        # Reset session sebelum setiap pengujian login
        if method == "POST":
            with client.session_transaction() as session:
                session.clear()

        start = perf_counter_ns()

        if method == "POST":
            response = client.post(
                endpoint,
                data={
                    "email": EMAIL,
                    "password": password
                },
                follow_redirects=False
            )
        else:
            response = client.get(
                endpoint,
                follow_redirects=False
            )

        # Memastikan response body telah dibaca
        response.get_data()

        end = perf_counter_ns()

        if response.status_code != expected_status:
            raise RuntimeError(
                f"{test_id}: Expected {expected_status}, "
                f"received {response.status_code}"
            )

        if method == "POST":
            validate_login(client, response)

        # Warm-up tidak dimasukkan dalam hasil
        if i >= WARMUP:
            execution_times.append(
                (end - start) / 1_000_000
            )

    stats = calculate_statistics(execution_times)

    result = {
        "test_id": test_id,
        "description": description,
        "endpoint": endpoint,
        "method": method,
        "application_mode": APP_MODE,
        "iterations": ITERATIONS,
        "expected_status": expected_status,
        "actual_status": response.status_code,
        **stats
    }

    print("-" * 65)
    print(f"Test ID       : {test_id}")
    print(f"Description   : {description}")
    print(f"Endpoint      : {endpoint}")
    print(f"Method        : {method}")
    print(f"Iterations    : {ITERATIONS}")
    print(f"HTTP Status   : {response.status_code}")
    print(f"Minimum       : {stats['min_ms']:.6f} ms")
    print(f"Maximum       : {stats['max_ms']:.6f} ms")
    print(f"Mean          : {stats['mean_ms']:.6f} ms")
    print(f"Median        : {stats['median_ms']:.6f} ms")
    print(f"Std Deviation : {stats['std_dev_ms']:.6f} ms")
    print(f"P95           : {stats['p95_ms']:.6f} ms")

    return result


def generate_report(results):
    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    file_path = RESULTS_DIR / (
        f"response_time_{APP_MODE}_{timestamp}.csv"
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

    print("=" * 65)
    print("RESPONSE TIME REPORT GENERATED")
    print(f"Mode       : {APP_MODE.upper()}")
    print(f"Total Data : {len(results)}")
    print(f"File       : {file_path}")
    print("=" * 65)


def main():
    print("=" * 65)
    print("SECUREDATA APPLICATION RESPONSE TIME TESTING")
    print("=" * 65)

    print(f"Application Mode    : {APP_MODE.upper()}")
    print(f"Database            : {DB_PATH}")
    print(f"Iterations per test : {ITERATIONS}")
    print(f"Warm-up per test    : {WARMUP}")

    password = getpass("Demo Password: ")

    # Verifikasi autentikasi awal
    client = app.test_client()
    authenticate(client, password)

    print("Authentication: SUCCESS")

    results = []

    for test_case in TEST_CASES:
        results.append(
            run_test(test_case, password)
        )

    print("=" * 65)
    print("APPLICATION RESPONSE TIME SUMMARY")
    print("=" * 65)

    print(f"Total Test Cases : {len(results)}")
    print(
        f"Total Iterations : "
        f"{len(results) * ITERATIONS}"
    )

    print("-" * 65)

    print(
        f"{'Test ID':<12}"
        f"{'Description':<20}"
        f"{'Mean (ms)':<16}"
        f"{'P95 (ms)':<15}"
    )

    for result in results:
        print(
            f"{result['test_id']:<12}"
            f"{result['description']:<20}"
            f"{result['mean_ms']:<16.6f}"
            f"{result['p95_ms']:<15.6f}"
        )

    generate_report(results)


if __name__ == "__main__":
    main()