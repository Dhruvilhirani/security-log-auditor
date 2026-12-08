from audit_script import validate_attempts, classify, calculate_total, run_audit

TEST_SETTINGS = {
    "department": "IT Security",
    "medium_limit": 3,
    "high_limit": 5,
}


# Test 1: Valid input & correct processing (AC1 & AC2)
def test_valid_processing():
    assert validate_attempts("2") == (True, 2)
    assert validate_attempts("6") == (True, 6)
    assert classify(2, TEST_SETTINGS) == "LOW"
    assert classify(4, TEST_SETTINGS) == "MEDIUM"
    assert classify(6, TEST_SETTINGS) == "HIGH"
    assert calculate_total([2, 6, 4]) == 12


# Test 2: Invalid inputs handled safely without crashing (AC3)
def test_invalid_inputs():
    assert validate_attempts("") == (False, "Missing attempts")
    assert validate_attempts("abc") == (False, "Invalid attempts")
    assert validate_attempts("-10") == (False, "Attempts must be positive")


# Test 3: Edge cases — zero boundary & missing file error handling (AC3)
def test_edge_cases():
    assert validate_attempts("0") == (False, "Attempts must be positive")
    assert run_audit(csv_file="missing_file.csv") is None