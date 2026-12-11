SECURED_TEST_CASES = [
    {
        "test_id": "AT-03",
        "description": "Authorized access to own data",
        "endpoint": "/user/2",
        "expected_status": 200,
        "authenticated": True
    },
    {
        "test_id": "AT-04",
        "description": "Unauthorized access to Siti data",
        "endpoint": "/user/3",
        "expected_status": 403,
        "authenticated": True
    },
    {
        "test_id": "AT-05",
        "description": "Unauthorized access to Budi data",
        "endpoint": "/user/4",
        "expected_status": 403,
        "authenticated": True
    },
    {
        "test_id": "AT-06",
        "description": "Unauthorized access to Admin data",
        "endpoint": "/user/1",
        "expected_status": 403,
        "authenticated": True
    },
    {
        "test_id": "AT-07",
        "description": "Access to nonexistent user",
        "endpoint": "/user/999",
        "expected_status": 404,
        "authenticated": True
    },
    {
        "test_id": "AT-08",
        "description": "Unauthenticated access",
        "endpoint": "/user/2",
        "expected_status": 302,
        "authenticated": False
    }
]