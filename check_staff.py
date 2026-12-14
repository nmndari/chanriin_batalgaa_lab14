#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import date

AS_OF = date(2026, 9, 1)
UPDATED_CUTOFF = date(2024, 9, 1)
REQUIRED_FIELDS = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
OPTIONAL_FIELDS = ("ext_phone", "room")
JOB_TITLES = frozenset({
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
})
EDUCATION_LEVELS = frozenset({"Бакалавр", "Магистр", "Доктор"})
STAFF_ID_RE = re.compile(r"S[0-9]{5}\Z")
EMAIL_RE = re.compile(r"[^\s@,;]+@[^\s@.,;]+(?:\.[^\s@.,;]+)+\Z")
PHONE_RE = re.compile(r"[0-9]{4}\Z")
ROOM_RE = re.compile(r"[0-9]{3}\Z")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")


def _raw_text(value):
    return "" if value is None else str(value)


def _text(value):
    return _raw_text(value).strip()


def _is_placeholder(value):
    """Толинд нэрлэсэн дутуу утгууд; 'байхгvй'-ийн v нь латин үсэг байж болно."""
    normalized = _text(value).casefold().replace("v", "ү")
    return normalized in {"", "-", "0", "мэдээлэл байхгүй"}


def _is_cyrillic_letter(char):
    return char.isalpha() and "CYRILLIC" in unicodedata.name(char, "")


def _parse_iso_date(value):
    value = _raw_text(value)
    if not DATE_RE.fullmatch(value):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def _is_valid_room(value):
    value = _raw_text(value)
    if ROOM_RE.fullmatch(value):
        return True
    return (
        len(value) == 4
        and ROOM_RE.fullmatch(value[:3]) is not None
        and _is_cyrillic_letter(value[3])
        and value[3].islower()
    )


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: яг ижил мөр; U2: нэг staff_id өөр нэртэй хүнд олгогдсон."""
    found = []
    seen_rows = set()
    people_by_id = defaultdict(set)
    for n, r in rows:
        key = tuple(r.values())
        if key in seen_rows:
            found.append((n, "U1 яг ижил мөр"))
        seen_rows.add(key)

        staff_id = _text(r.get("staff_id"))
        if _is_placeholder(staff_id):
            continue
        lastname = _text(r.get("lastname"))
        firstname = _text(r.get("firstname"))
        if _is_placeholder(lastname) or _is_placeholder(firstname):
            continue
        person = (lastname, firstname)
        previous_people = people_by_id[staff_id]
        if any(previous != person for previous in previous_people):
            found.append((n, f"U2 staff_id={staff_id} өөр овог/нэртэй хүнд давхар олгогдсон"))
        previous_people.add(person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал утга хоосон/placeholder, мөн optional талбарт placeholder."""
    found = []
    for n, r in rows:
        missing = []
        for field in REQUIRED_FIELDS:
            if _is_placeholder(r.get(field)):
                missing.append(field)
        # Optional талбар хоосон байж болно; харин тольд нэрлэсэн placeholder нь
        # утгагүй гэж тохирсон тул completeness-ийн зөрчил хэвээр.
        for field in OPTIONAL_FIELDS:
            value = _raw_text(r.get(field))
            if value and _is_placeholder(value):
                missing.append(field)
        if missing:
            found.append((n, f"C1 утгагүй/дутуу: {', '.join(missing)}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """V1-V6: ID, email, утас, өрөө, hire_date, updated_at."""
    found = []
    for n, r in rows:
        staff_id = _raw_text(r.get("staff_id"))
        if staff_id and not _is_placeholder(staff_id) and not STAFF_ID_RE.fullmatch(staff_id):
            found.append((n, "V1 staff_id формат буруу (S + 5 орон)"))

        email = _raw_text(r.get("email"))
        if email and not _is_placeholder(email) and not EMAIL_RE.fullmatch(email):
            found.append((n, "V2 email формат буруу (нэг локал@домэйн.tld хаяг шаардлагатай)"))

        phone = _raw_text(r.get("ext_phone"))
        if phone and not _is_placeholder(phone) and not PHONE_RE.fullmatch(phone):
            found.append((n, "V3 ext_phone формат буруу (яг 4 орон)"))

        room = _raw_text(r.get("room"))
        if room and not _is_placeholder(room) and not _is_valid_room(room):
            found.append((n, "V4 room формат буруу (3 орон + optional кирилл жижиг үсэг)"))

        hire_date = _raw_text(r.get("hire_date"))
        if hire_date and not _is_placeholder(hire_date):
            parsed_hire_date = _parse_iso_date(hire_date)
            if parsed_hire_date is None:
                found.append((n, "V5 hire_date формат/огноо буруу (YYYY-MM-DD)"))
            elif parsed_hire_date > AS_OF:
                found.append((n, f"V5 hire_date={hire_date} as-of {AS_OF.isoformat()} огнооноос хойш"))

        updated_at = _raw_text(r.get("updated_at"))
        if updated_at and not _is_placeholder(updated_at) and _parse_iso_date(updated_at) is None:
            found.append((n, "V6 updated_at формат/огноо буруу (YYYY-MM-DD)"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """S1-S3: нэрний бичиг, илүү зай, хяналттай утгуудын яг бичлэг."""
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            value = _raw_text(r.get(field))
            if not value or _is_placeholder(value):
                continue
            if any(char != "-" and not char.isspace() and not _is_cyrillic_letter(char) for char in value):
                found.append((n, f"S1 {field} кирилл бус/зөвшөөрөөгүй тэмдэгттэй"))
            if any(char.isspace() for char in value):
                found.append((n, f"S2 {field} илүү зайтай"))

        job_title = _raw_text(r.get("job_title"))
        if job_title and not _is_placeholder(job_title) and job_title not in JOB_TITLES:
            found.append((n, f"S3 job_title хяналттай жагсаалтад байхгүй: {job_title}"))

        education = _raw_text(r.get("education"))
        if education and not _is_placeholder(education) and education not in EDUCATION_LEVELS:
            found.append((n, f"S3 education яг зөвшөөрсөн бичлэг биш: {education}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1-A2: unit_id ба тухайн нэгжийн нэрийг лавлахтай тулгана."""
    found = []
    for n, r in rows:
        unit_id = _raw_text(r.get("unit_id"))
        unit_name = _raw_text(r.get("unit_name"))
        if not unit_id or _is_placeholder(unit_id):
            continue
        if unit_id not in units:
            found.append((n, f"A1 unit_id={unit_id} units.csv-д байхгүй"))
        elif unit_name and not _is_placeholder(unit_name) and unit_name != units[unit_id]:
            found.append((n, f"A2 unit_name={unit_name!r} unit_id={unit_id}-ийн лавлах нэртэй таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: хүчинтэй updated_at нь 2024-09-01-ээс өмнө бол хуучирсан."""
    found = []
    for n, r in rows:
        updated_at = _raw_text(r.get("updated_at"))
        if not updated_at or _is_placeholder(updated_at):
            continue
        parsed = _parse_iso_date(updated_at)
        # Форматын алдааг Validity (V6) дангаараа мэдээлнэ.
        if parsed is not None and parsed < UPDATED_CUTOFF:
            found.append((n, f"T1 updated_at={updated_at} хуучирсан (< {UPDATED_CUTOFF.isoformat()})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = defaultdict(int)
    keys_by_row = []
    for n, r in rows:
        key = tuple(r.get(field) for field in qi)
        counts[key] += 1
        keys_by_row.append((n, key))
    return [n for n, key in keys_by_row if counts[key] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
