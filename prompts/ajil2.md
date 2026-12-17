# Ажил 2 — Код → нэгжийн тест: prompt ба AI-ийн хариу

- **AI:** OpenAI Codex (VS Code өргөтгөл, codex-cli 0.177.0-alpha.2.1)
- **Загвар:** `gpt-6-luna` (reasoning effort: xhigh)
- **Огноо:** 2026-12-13, 23:15 (UTC+8)
- **Оролт:** Codex агент `validators.py`-г **бүтнээр нь** (docstring дахь спецификаци + код) өөрөө уншсан.

## Prompt

Ажил 2-ын даалгаврын хэсгийг зураг (screenshot) хэлбэрээр Codex-д өгсөн. Зургийн текст:

> **Ажил 2: Код → нэгжийн тест — зөрүү илрүүлэлт (25 мин)**
>
> validators.py-гийн docstring нь СПЕЦИФИКАЦИ, код нь хэрэгжүүлэлт. Хоёр нь хэд хэдэн газар ЗӨРДӨГ.
>
> - AI-д ФАЙЛЫГ БҮТНЭЭР нь (спецификаци + код) өгч Лекц 14-ийн prompt-оор pytest тестүүд бичүүл: "код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич". Тестүүдийг tests_ai/test_validators.py-д хадгалж засахаас ӨМНӨ commit хий.
>   `pytest tests_ai/ -v 2>&1 | tee results/pytest-ai-before.txt  # хэдэн тест унав?`
> - Унасан тест БҮРД шийдвэр гаргаж README-ийн хүснэгтэд бүртгэ: Тест | Юуг шалгасан | Шийдвэр (кодын алдаа / тестийн алдаа / спецификаци тодорхойгүй) | Үндэслэл. Спецификаци тодорхойгүй (ж: "a@.com", "A@TEST.COM") бол аль нэг тайлбарыг сонгож үндэслэлээ бич — тестийг зүгээр устгаж болохгүй.
> - Кодын алдаа гэж шийдсэн зөрүүнүүдээ validators.py-д ЗАСАЖ бүх тестийг ногоон болго. Засвар нь ТУСДАА commit (зөвхөн validators.py өөрчлөгдсөн), тестийн засвар/хасалт өөр commit-д:
>   `pytest tests_ai/ -v 2>&1 | tee results/pytest-ai-after.txt  # бүгд ногоон`
> - Анхаар: тестийн хүлээлтийг кодын одоогийн үр дүнд тааруулж «ногоон болгох» нь зөрүүг нуух явдал. Багш таны validators.py-г спецификацийн өөрийн тестээр шалгана.
> - Туршилт: эхлээд ЗӨВХӨН кодыг (docstring-гүй) AI-д өгч тест бичүүлээд (tests_ai_code_only/) харьцуул — унасан тест гарсан уу? Яагаад? Гаралтыг results/pytest-ai-code-only.txt-д. README-д 2-3 өгүүлбэр (Лекц 14: AI юуг үнэн гэж үзэх нь оролтоос хамаардаг).

## AI-ийн хариу (гол хэсгүүд)

### 1. Төлөвлөгөө

> Зураг дээрх Ажил 2-ын зааврыг дагана: эхлээд `validators.py`-ийн docstring-ийг спецификаци гэж үзэж тестүүдийг бичиж, эхний үр дүнг хадгална. Дараа нь унасан тест бүрийг README-д ангилж, кодын алдааг засах эсэхийг шийдээд, кодын-only туршилтыг тусад нь бүртгэнэ.

### 2. Спецификацид суурилсан тест — `tests_ai/test_validators.py` (commit `95aebd3`, AI-ийн бичсэнээр өөрчлөлтгүй)

```python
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
```

> Спецификацид суурилсан эхний pytest файл бэлэн: и-мэйлийн `@`, домэйны цэг, локал хэсэг, хориглосон домэйн болон нууц үгийн урт/найрлагын хилүүдийг шалгана. Спецификацид хоёрдмол `a@.com`, `A@TEST.COM`-д сонгосон тайлбарыг тестэд тэмдэглэсэн.

### 3. Эхний ажиллуулалтын дүгнэлт

> Эхний suite-д 16 параметртэй шалгалтаас 6 унасан: 4 нь кодын тодорхой зөрчил, 2 нь README-д үндэслэлээ бичсэн спецификацийн хоёрдмол нөхцөл. Кодын-only туршилтад docstring-гүйгээр бичсэн 14 characterization шалгалт бүгд одоогийн хэрэгжүүлэлтийг баталж гарлаа. Одоо зөвхөн спецификацтай нийцэхээр `validators.py`-г засна.

### 4. AI-ийн санал болгосон `validators.py` засвар (commit `efa0bc6`)

```diff
 def is_valid_email(email):
-    if "@" not in email:
+    if email.count("@") != 1:
         return False
-    if email.endswith("@test.com"):
+
+    local_part, domain = email.split("@")
+    if not local_part:
+        return False
+    if "." not in domain:
+        return False
+    if domain.startswith("."):
+        return False
+    if domain.lower() == "test.com":
         return False
     return True
```

### 5. Кодын-only туршилт — `tests_ai_code_only/test_validators_code_only.py` (commit `e2a8459`)

Хүлээгдэх үр дүнг кодын одоогийн үйлдлээс авсан тул `a@@b.co`, `a@bco`, `@b.co`, `A@TEST.COM` зэргийг `True` гэж хүлээж байна:

```python
pytest.param("a@@b.co", True, id="multiple-at-accepted-by-code"),
pytest.param("a@bco", True, id="domain-without-dot-accepted-by-code"),
pytest.param("@b.co", True, id="empty-local-accepted-by-code"),
pytest.param("A@TEST.COM", True, id="uppercase-test-domain-not-blocked"),
pytest.param("a@.com", True, id="empty-domain-label-accepted-by-code"),
```

**Хязгаарлалт:** Энэ тестийг тусдаа шинэ чатад зөвхөн кодыг өгч бичүүлээгүй. Codex нэг session дотроо, docstring-ийг өмнө нь уншсаны дараа "зөвхөн кодын үйлдлээр" бичсэн.

### 6. Эцсийн хариу

> - Спецификацид суурилсан тестүүдийг tests_ai/test_validators.py-д нэмээд код засахаас өмнө commit хийсэн.
> - Эхний ажиллуулалтаар **6 унаж, 10 нь тэнцсэн**. README-д унасан тест бүрийг ангилж, `a@.com` болон `A@TEST.COM`-д сонгосон тайлбарын үндэслэлийг бичсэн.
> - validators.py-г спецификацтай нийцүүлж, зөвхөн энэ файл орсон тусдаа commit хийсэн. Дараах suite **16/16 PASS**.
> - Код-only туршилтын 14 тест засвараас өмнө бүгд PASS болсон. Энэ нь тестүүд кодын одоогийн логикийг дагавал зөрчлийг илрүүлэхгүйг харуулж байгааг README-д тайлбарлав.
