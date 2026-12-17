
import csv
import re
import sys

EXPECTED_ROWS = 20

def check_data(file_name):
    errors = []

    with open(file_name, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != ["name", "email", "age", "country", "role"]:
            print("CSV баганын нэр буруу байна.")
            return

        rows = list(reader)

    # Мөрийн тоо шалгах
    if len(rows) != EXPECTED_ROWS:
        errors.append(f"Мөрийн тоо: {len(rows)} — 20 байх ёстой")

    emails = {}

    for i, row in enumerate(rows, start=2):

        # Хоосон утга шалгах
        for field in ["name", "email", "age", "country", "role"]:
            value = (row.get(field) or "").strip()

            if not value:
                errors.append(f"Мөр {i}: {field} хоосон")

        # Email шалгах
        email = (row.get("email") or "").strip()

        if email:
            if not re.match(r"^[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}$", email):
                errors.append(f"Мөр {i}: email='{email}' — формат буруу")

            email_key = email.lower()

            if email_key not in emails:
                emails[email_key] = []

            emails[email_key].append(i)

        # Нас шалгах
        age_text = (row.get("age") or "").strip()

        if age_text:
            try:
                age = int(age_text)

                if age <= 0 or age >= 120:
                    errors.append(f"Мөр {i}: age={age} — мужаас гадуур")

            except ValueError:
                errors.append(f"Мөр {i}: age='{age_text}' — бүхэл тоо биш")

    # Давхардсан email шалгах
    for email, line_numbers in emails.items():
        if len(line_numbers) > 1:
            lines = ", ".join(str(line) for line in line_numbers)
            errors.append(f"Мөр {lines}: {email} давхардсан")

    # Шалгалтын үр дүн
    if errors:
        for error in errors:
            print(error)

        print("Нийт асуудал:", len(errors))
    else:
        print("Өгөгдөл шалгахад асуудал илэрсэнгүй.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Хэрэглээ: python3 check_data.py users.csv")
    else:
        check_data(sys.argv[1])
