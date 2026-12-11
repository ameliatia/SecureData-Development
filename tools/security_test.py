import requests
import time
from getpass import getpass

BASE_URL = "http://127.0.0.1:5000"


# AT-01: Connection Testing
def check_connection():
    print("=" * 60)
    print("AT-01 - CONNECTION TESTING")
    print("=" * 60)

    try:
        start_time = time.perf_counter()

        response = requests.get(
            BASE_URL,
            timeout=10,
            allow_redirects=False
        )

        response_time = (
            time.perf_counter() - start_time
        ) * 1000

        success = response.status_code == 200

        print(f"Target        : {BASE_URL}")
        print(f"HTTP Status   : {response.status_code}")
        print(f"Response Time : {response_time:.2f} ms")
        print(f"Connection    : {'SUCCESS' if success else 'FAILED'}")
        print(f"Test Result   : {'PASS' if success else 'FAIL'}")

        return success

    except requests.exceptions.RequestException as error:
        print(f"Error       : {error}")
        print("Test Result : FAIL")
        return False


# AT-02: Authentication Testing
def test_authentication():
    print("\n" + "=" * 60)
    print("AT-02 - AUTHENTICATION TESTING")
    print("=" * 60)

    email = "andi@securedata.test"
    password = getpass("Demo Password : ")

    login_data = {
        "email": email,
        "password": password
    }

    try:
        with requests.Session() as session:

            # Verify dashboard requires authentication
            before_login = session.get(
                f"{BASE_URL}/dashboard",
                timeout=10,
                allow_redirects=False
            )

            # Send login request
            start_time = time.perf_counter()

            response = session.post(
                f"{BASE_URL}/login",
                data=login_data,
                timeout=10,
                allow_redirects=False
            )

            response_time = (
                time.perf_counter() - start_time
            ) * 1000

            # Verify authenticated dashboard
            dashboard = session.get(
                f"{BASE_URL}/dashboard",
                timeout=10,
                allow_redirects=False
            )

            session_exists = "session" in session.cookies

            success = (
                before_login.status_code == 302
                and response.status_code == 302
                and dashboard.status_code == 200
                and session_exists
            )

            print(f"Account          : {email}")
            print(f"Before Login     : {before_login.status_code}")
            print(f"Login Status     : {response.status_code}")
            print(f"Dashboard Status : {dashboard.status_code}")
            print(f"Response Time    : {response_time:.2f} ms")
            print(f"Session Cookie   : {'EXISTS' if session_exists else 'NOT FOUND'}")
            print(f"Authentication   : {'SUCCESS' if success else 'FAILED'}")
            print(f"Test Result      : {'PASS' if success else 'FAIL'}")

            return success

    except requests.exceptions.RequestException as error:
        print(f"Error       : {error}")
        print("Test Result : FAIL")
        return False

# Testing Summary
def display_summary(results):

    total = len(results)

    passed = sum(
        1 for item in results
        if item["result"] == "PASS"
    )

    failed = sum(
        1 for item in results
        if item["result"] == "FAIL"
    )

    success_rate = (
        passed / total * 100
        if total else 0
    )

    average_time = (
        sum(
            item["response_time_ms"]
            for item in results
        ) / total
        if total else 0
    )

    print("\n" + "=" * 60)
    print("SECURITY TESTING SUMMARY")
    print("=" * 60)

    print(f"Total Test Cases : {total}")
    print(f"Passed           : {passed}")
    print(f"Failed           : {failed}")
    print(f"Success Rate     : {success_rate:.2f}%")
    print(f"Average Time     : {average_time:.2f} ms")

    print("=" * 60)

# Main Program
if __name__ == "__main__":
    print("=" * 60)
    print("SECUREDATA AUTOMATED SECURITY TESTING")
    print("=" * 60)

    if check_connection():
        test_authentication()

    print("\n" + "=" * 60)
    print("TESTING COMPLETED")
    print("=" * 60)


# Test Result Validation
def validate_result(test_case, actual_status, response_time):

    expected_status = test_case["expected_status"]

    result = (
        "PASS"
        if actual_status == expected_status
        else "FAIL"
    )

    return {
        "test_id": test_case["test_id"],
        "description": test_case["description"],
        "endpoint": test_case["endpoint"],
        "expected_status": expected_status,
        "actual_status": actual_status,
        "response_time_ms": round(response_time, 2),
        "result": result
    }


# Display Test Result
def display_result(result):

    print("-" * 60)
    print(f"Test ID         : {result['test_id']}")
    print(f"Description     : {result['description']}")
    print(f"Endpoint        : {result['endpoint']}")
    print(f"Expected Status : {result['expected_status']}")
    print(f"Actual Status   : {result['actual_status']}")
    print(f"Response Time   : {result['response_time_ms']:.2f} ms")
    print(f"Test Result     : {result['result']}")