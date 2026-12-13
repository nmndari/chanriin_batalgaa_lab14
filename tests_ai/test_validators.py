"""Specification-driven tests for validators.py."""

import pytest

import validators


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        pytest.param("a@b.co", True, id="one-at-and-domain-dot"),
        pytest.param("first.last@sub.example.org", True, id="multiple-domain-dots"),
        pytest.param("ab.example.com", False, id="missing-at"),
        pytest.param("a@@b.co", False, id="multiple-at-signs"),
        pytest.param("a@bco", False, id="no-dot-after-at"),
        pytest.param("a.b@co", False, id="dot-only-before-at"),
        pytest.param("@b.co", False, id="empty-local-part"),
        pytest.param("a@test.com", False, id="blocked-test-domain"),
        # Chosen interpretation: domain names are case-insensitive, so the
        # reserved test.com domain remains blocked when written in uppercase.
        pytest.param("A@TEST.COM", False, id="blocked-domain-uppercase"),
        # Chosen interpretation: a dotted domain needs a non-empty label
        # before the dot; the spec's example is b.co, not .com.
        pytest.param("a@.com", False, id="empty-domain-label-before-dot"),
    ],
)
def test_is_valid_email_matches_specification(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        pytest.param("Ab1!xyz", "weak", id="seven-characters-is-weak"),
        pytest.param("", "weak", id="empty-is-shorter-than-eight"),
        pytest.param("abcdefgh", "medium", id="eight-letters-only-is-medium"),
        pytest.param("12345678", "medium", id="eight-digits-only-is-medium"),
        pytest.param("abc12345", "strong", id="eight-with-letter-and-digit-is-strong"),
        pytest.param("Abc12345!XYZ", "strong", id="long-with-letter-and-digit-is-strong"),
    ],
)
def test_password_strength_matches_specification(password, expected):
    assert validators.password_strength(password) == expected
