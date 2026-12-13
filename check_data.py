#!/usr/bin/env python3
"""Check the required quality rules for the synthetic users CSV."""

import csv
import re
import sys
from collections import defaultdict


EXPECTED_ROWS = 20
FIELDS = ("name", "email", "age", "country", "role")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def check_data(csv_path):
    issues = []
    try:
        with open(csv_path, encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if tuple(reader.fieldnames or ()) != FIELDS:
                print(f"Толгой мөр буруу: {reader.fieldnames!r} (хүлээгдсэн: {','.join(FIELDS)})")
                return 1
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as error:
        print(f"CSV уншиж чадсангүй: {error}")
        return 1

    if len(rows) != EXPECTED_ROWS:
        issues.append(f"Мөрийн тоо: {len(rows)} — {EXPECTED_ROWS} байх ёстой")

    email_rows = defaultdict(list)

    # DictReader-ийн эхний өгөгдөл 2-р мөрөөс эхэлнэ (толгой мөр = 1).
    for line_number, row in enumerate(rows, start=2):
        for field in FIELDS:
            value = row.get(field)
            if value is None or not value.strip():
                issues.append(f"Мөр {line_number}: {field} хоосон")

        email = (row.get("email") or "").strip()
        if email:
            if not EMAIL_RE.fullmatch(email):
                issues.append(f"Мөр {line_number}: email={email!r} — формат буруу")
            email_rows[email.casefold()].append((line_number, email))

        age_text = (row.get("age") or "").strip()
        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                issues.append(f"Мөр {line_number}: age={age_text!r} — бүхэл тоо биш")
            else:
                if not 0 < age < 120:
                    issues.append(f"Мөр {line_number}: age={age} — мужаас гадуур (0 < age < 120)")

    for entries in email_rows.values():
        if len(entries) > 1:
            line_numbers = ", ".join(str(line) for line, _ in entries)
            email = entries[0][1]
            issues.append(f"Мөр {line_numbers}: {email} — и-мэйл давхардсан")

    if issues:
        print(f"Шалгасан файл: {csv_path}")
        for issue in issues:
            print(issue)
        print(f"Нийт асуудал: {len(issues)}")
        return 1

    print(f"Шалгасан файл: {csv_path}")
    print(f"Өгөгдлийн мөр: {len(rows)}")
    print("Асуудал илрээгүй.")
    return 0


def main(argv):
    if len(argv) != 2:
        print("Хэрэглээ: python3 check_data.py <csv-файл>")
        return 2
    return check_data(argv[1])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
