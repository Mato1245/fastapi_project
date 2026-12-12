# loads pytest - testing framework
import pytest

# validate integers
def test_equal_or_not_equal():
    assert 3 == 3
    assert 3 != 1

# validate instance
def test_is_isinstance():
    assert isinstance('this is a string', str)
    assert not isinstance('10', int)

# validate booleans
def test_boolean():
    validated = True
    assert validated is True
    assert ('hello' == 'Word') is False

# validate types
def test_type():
    assert type('Hello is str')
    assert type('World' is not int)

# validate < or >
def test_greater_and_less_than():
    assert 7 > 3
    assert 4 < 10

# validate types
def test_list():
    num_list = [1,2,3,4,5]
    any_list = [False, False]
    assert 1 in num_list
    assert 7 not in num_list
    assert all(num_list)
    assert not any(any_list)


""" 1. The class being tested.
# A simple data class: __init__ runs when you create a 
# Student nd stores each argument on the object (self).
"""
class Student:
    def __init__(self, first_name: str, last_name: str, major: str, years: int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.years = years

""" 2. The fixture.
# Turns this function into reusable setup that any test can ask for by name. p
# ytest calls it before the test runs and passes the returned Student in.
"""
@pytest.fixture
def default_student():
    return Student("John", "Doe", "Computer Science", 3)


""" 3. The test.
# The parameter name matches the fixture name, so pytest injects the Student.
# Each assert checks one attribute; the message after the comma
# is shown only if that assert fails.
"""
def test_student_initialization(default_student):
    assert default_student.first_name == "John", "First name should be John"
    assert default_student.last_name == "Doe", "Last name should be Doe"
    assert default_student.major == "Computer Science", "Major should be Computer Science"
    assert default_student.years == 3, "Years should be 3" 