from tools.test_cases import SECURED_TEST_CASES

from tools.security_test import (
    validate_result,
    display_result,
    display_summary
)

from tools.report_generator import generate_report


def main():

    results = []

    simulated_statuses = [
        200, 403, 403, 403, 404, 302
    ]

    simulated_times = [
        25.5, 28.2, 26.8, 30.1, 24.7, 20.3
    ]

    for test_case, status, duration in zip(
        SECURED_TEST_CASES,
        simulated_statuses,
        simulated_times
    ):

        result = validate_result(
            test_case,
            status,
            duration
        )

        results.append(result)

        display_result(result)

    display_summary(results)

    generate_report(
        results,
        mode="integration_simulation"
    )


if __name__ == "__main__":
    main()