import time
from getpass import getpass

from app import app, APP_MODE

from tools.test_cases import SECURED_TEST_CASES

from tools.security_test import (
    validate_result,
    display_result,
    display_summary
)

from tools.report_generator import generate_report


def main():

    results = []

    print("=" * 60)
    print("SECUREDATA AUTOMATED SECURITY TESTING")
    print(f"MODE: {APP_MODE.upper()}")
    print("=" * 60)

    if APP_MODE != "secured":
        print("ERROR: Application is not in secured mode.")
        return

    email = "andi@securedata.test"
    password = getpass("Demo Password : ")

    # Separate authenticated and anonymous clients
    authenticated_client = app.test_client()
    anonymous_client = app.test_client()

    # Authentication
    login_response = authenticated_client.post(
        "/login",
        data={
            "email": email,
            "password": password
        },
        follow_redirects=False
    )

    with authenticated_client.session_transaction() as session:
        login_success = (
            login_response.status_code == 302
            and session.get("user_id") == 2
            and session.get("role") == "user"
        )

    if not login_success:
        print("Authentication : FAILED")
        print("Testing aborted.")
        return

    print("Authentication : SUCCESS")

    # Execute test cases
    for test_case in SECURED_TEST_CASES:

        client = (
            authenticated_client
            if test_case["authenticated"]
            else anonymous_client
        )

        start_time = time.perf_counter()

        response = client.get(
            test_case["endpoint"],
            follow_redirects=False
        )

        response_time = (
            time.perf_counter() - start_time
        ) * 1000

        result = validate_result(
            test_case,
            response.status_code,
            response_time
        )

        results.append(result)

        display_result(result)

    # Display testing summary
    display_summary(results)

    # Generate CSV report
    generate_report(
        results,
        mode="secured_flask_test"
    )


if __name__ == "__main__":
    main()