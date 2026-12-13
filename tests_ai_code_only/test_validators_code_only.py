"""Characterization tests written from validators.py implementation only."""

import pytest

import validators


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        pytest.param("a@b.co", True, id="contains-at-and-not-blocked"),
        pytest.param("not-an-email", False, id="no-at"),
        pytest.param("a@@b.co", True, id="multiple-at-accepted-by-code"),
        pytest.param("a@bco", True, id="domain-without-dot-accepted-by-code"),
        pytest.param("@b.co", True, id="empty-local-accepted-by-code"),
        pytest.param("a@test.com", False, id="lowercase-test-domain-blocked"),
        pytest.param("A@TEST.COM", True, id="uppercase-test-domain-not-blocked"),
        pytest.param("a@.com", True, id="empty-domain-label-accepted-by-code"),
        pytest.param("a@sub.test.com", True, id="subdomain-not-blocked-by-code"),
    ],
)
def test_email_behavior_as_implemented(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        pytest.param("", "weak", id="empty-password-weak"),
        pytest.param("Ab1!xyz", "weak", id="seven-characters-weak"),
        pytest.param("abcdefgh", "medium", id="letters-only-medium"),
        pytest.param("12345678", "medium", id="digits-only-medium"),
        pytest.param("abc12345", "strong", id="letter-and-digit-strong"),
    ],
)
def test_password_behavior_as_implemented(password, expected):
    assert validators.password_strength(password) == expected
