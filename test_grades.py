import pytest
from grades import calculate_average, get_highest_grade, is_valid_grade, get_status

def test_calculate_average():
    assert calculate_average([100, 85, 90]) == pytest.approx(91.67, abs=0.01)
    assert calculate_average([50, 50, 50]) == 50
    assert calculate_average([75]) == 75
    assert calculate_average([]) == 0

def test_get_highest_grade():
    assert get_highest_grade([100, 85, 90]) == 100
    assert get_highest_grade([50, 50, 50]) == 50
    assert get_highest_grade([75]) == 75
    assert get_highest_grade([]) == 0

def test_empty_list():
    assert calculate_average([]) == 0
    assert get_highest_grade([]) == 0

def test_single_grade():
    assert calculate_average([100]) == 100
    assert get_highest_grade([100]) == 100

def test_valid_grade():
    assert is_valid_grade(100) == True
    assert is_valid_grade(50) == True
    assert is_valid_grade(75) == True
    assert is_valid_grade(0) == True
    assert is_valid_grade(-1) == False
    assert is_valid_grade(101) == False

def test_invalid_grade():
    assert is_valid_grade("100") == False
    assert is_valid_grade(100.5) == False
    assert is_valid_grade(None) == False

def test_passed_status():
    assert get_status(90) == "Passed"
    assert get_status(60) == "Passed"
    assert get_status(59) == "Failed"
    assert get_status(0) == "Failed"

def test_failed_status():
    assert get_status(59) == "Failed"
    assert get_status(60) == "Passed"
    assert get_status(90) == "Passed"
    assert get_status(-1) == "Invalid Grade"

def test_invalid_grade_status():
    assert get_status("100") == "Invalid Grade"
    assert get_status(100.5) == "Invalid Grade"
    assert get_status(None) == "Invalid Grade"
