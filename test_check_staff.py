"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def codes(found):
    return [reason.split()[0] for _, reason in found]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_id_for_different_person_is_found():
    rows = rows_of(row(), row(staff_id="S10001", firstname="Сүх"))
    found = check_uniqueness(rows)
    assert [(n, reason.split()[0]) for n, reason in found] == [(3, "U2")]


def test_u2_same_id_for_same_person_is_not_flagged():
    rows = rows_of(row(), row(email="bold2.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_missing_name_is_not_assumed_to_be_a_different_person():
    rows = rows_of(row(firstname=""), row(staff_id="S10001", firstname="Сүх"))
    assert not any(reason.startswith("U2") for _, reason in check_uniqueness(rows))


def test_c1_required_empty_and_placeholder_values_are_found():
    rows = rows_of(row(email=""), row(education="мэдээлэл байхгvй"))
    assert [n for n, _ in check_completeness(rows)] == [2, 3]
    assert all(code == "C1" for code in codes(check_completeness(rows)))
    assert check_validity(rows) == []


def test_c1_blank_optional_fields_are_allowed():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_c1_optional_placeholder_is_found_and_skipped_by_validity():
    test_rows = rows_of(row(room="мэдээлэл байхгvй"))
    assert codes(check_completeness(test_rows)) == ["C1"]
    assert check_validity(test_rows) == []
    whitespace_only_room = rows_of(row(room="  "))
    assert codes(check_completeness(whitespace_only_room)) == ["C1"]


@pytest.mark.parametrize(
    ("overrides", "expected_code"),
    [
        pytest.param({"staff_id": "S1001"}, "V1", id="staff-id-format"),
        pytest.param({"email": "a@example.edu; b@example.edu"}, "V2", id="multiple-emails"),
        pytest.param({"ext_phone": "123"}, "V3", id="phone-format"),
        pytest.param({"room": "32а"}, "V4", id="room-format"),
        pytest.param({"hire_date": "2019/03/15"}, "V5", id="hire-date-format"),
        pytest.param({"hire_date": "2027-02-01"}, "V5", id="future-hire-date"),
        pytest.param({"updated_at": "2026-13-01"}, "V6", id="updated-at-calendar-date"),
    ],
)
def test_validity_finds_bad_values(overrides, expected_code):
    found = check_validity(rows_of(row(**overrides)))
    assert codes(found) == [expected_code]


def test_validity_accepts_well_formed_boundary_values():
    clean = row(
        staff_id="S12345", email="bold.b@example.edu", ext_phone="0012",
        room="321ө", hire_date="2026-09-01", updated_at="2024-09-01",
    )
    assert check_validity(rows_of(clean)) == []


def test_s1_latin_lookalike_in_cyrillic_name_is_found():
    found = check_consistency(rows_of(row(firstname="Эpдэнэ")))
    assert codes(found) == ["S1"]


def test_s2_extra_name_space_is_found():
    found = check_consistency(rows_of(row(lastname="Бат  ")))
    assert codes(found) == ["S2"]


def test_s3_noncanonical_controlled_value_is_found():
    found = check_consistency(rows_of(row(education="Магистр ")))
    assert codes(found) == ["S3"]


def test_consistency_accepts_cyrillic_hyphenated_names_and_allowed_values():
    clean = row(lastname="Эрдэнэ-Бат", firstname="Өлзий", job_title="Багш", education="Доктор")
    assert check_consistency(rows_of(clean)) == []


UNITS = {
    "U01": "Компьютерийн ухааны тэнхим",
    "U02": "Программ хангамжийн тэнхим",
}


def test_a1_unknown_unit_id_is_found():
    found = check_accuracy(rows_of(row(unit_id="U99", unit_name="Ямар нэгж")), UNITS)
    assert codes(found) == ["A1"]


def test_a2_unit_name_mismatch_is_found():
    found = check_accuracy(rows_of(row(unit_id="U01", unit_name="Программ хангамжийн тэнхим")), UNITS)
    assert codes(found) == ["A2"]


def test_accuracy_accepts_exact_reference_match():
    assert check_accuracy(rows_of(row()), UNITS) == []


def test_t1_date_older_than_cutoff_is_stale():
    found = check_timeliness(rows_of(row(updated_at="2024-08-31")))
    assert codes(found) == ["T1"]


def test_t1_cutoff_date_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t1_leaves_invalid_date_to_validity():
    test_rows = rows_of(row(updated_at="2026-13-01"))
    assert check_timeliness(test_rows) == []
    assert codes(check_validity(test_rows)) == ["V6"]
