"""
Vietnamese & English Date Normalizer
===================================

Chuẩn hóa cách nhập ngày tháng (VI + EN)
→ trả về chuỗi ISO format: YYYY-MM-DD

Dùng cho:
- Travel assistant
- Weather forecasting (phase 1)
"""

import re
import unicodedata
from datetime import datetime, timedelta
from typing import Optional


# ----------------------
# Text normalization
# ----------------------
def normalize_text(text: str) -> str:
    """
    Lowercase + remove Vietnamese accents
    """
    text = text.strip().lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return text


# ----------------------
# Main normalizer
# ----------------------
def normalize_date(
    date_input: str,
    *,
    max_days_ahead: int = 30,
    base_date: Optional[datetime] = None
) -> str:
    """
    Normalize Vietnamese / English date expressions
    → return ISO string YYYY-MM-DD
    """

    text = normalize_text(date_input)
    today = (base_date or datetime.now()).date()

    # ==================================================
    # 1. Absolute keywords (VI + EN)
    # ==================================================
    if text in {"hom nay", "nay", "today"}:
        return today.isoformat()

    if text in {"ngay mai", "mai", "tomorrow"}:
        return (today + timedelta(days=1)).isoformat()

    if text in {"ngay kia", "the day after tomorrow"}:
        return (today + timedelta(days=2)).isoformat()

    # ==================================================
    # 2. Simple relative phrases
    # ==================================================
    if text in {"tuan sau", "next week"}:
        return _validate(today + timedelta(weeks=1), today, max_days_ahead)

    if text in {"thang sau", "next month"}:
        return _validate(today + timedelta(days=30), today, max_days_ahead)

    # ==================================================
    # 3. Pattern: X days/weeks/months later
    #    - VI: 3 ngay nua
    #    - EN: in 3 days
    # ==================================================
    # Vietnamese
    match_vi = re.fullmatch(
        r"(\d+)\s*(ngay|tuan|thang)\s*(nua)?",
        text
    )
    if match_vi:
        value = int(match_vi.group(1))
        unit = match_vi.group(2)
        target = _add_time(today, value, unit)
        return _validate(target, today, max_days_ahead)

    # English
    match_en = re.fullmatch(
        r"in\s*(\d+)\s*(day|days|week|weeks|month|months)",
        text
    )
    if match_en:
        value = int(match_en.group(1))
        unit = match_en.group(2)
        target = _add_time(today, value, unit)
        return _validate(target, today, max_days_ahead)

    # ==================================================
    # 4. Absolute formats
    # ==================================================
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(text, fmt).date()
            return _validate(parsed, today, max_days_ahead)
        except ValueError:
            continue

    # ==================================================
    # 5. Fail
    # ==================================================
    raise ValueError(
        f"Không hiểu cách diễn đạt ngày tháng: '{date_input}'. "
        "Ví dụ hợp lệ: 'ngày mai', '3 ngày nữa', 'tomorrow', "
        "'in 2 weeks', '2025-12-30', '30/12/2025'"
    )


# ----------------------
# Helpers
# ----------------------
def _add_time(base_date, value, unit):
    if unit in {"ngay", "day", "days"}:
        return base_date + timedelta(days=value)
    if unit in {"tuan", "week", "weeks"}:
        return base_date + timedelta(weeks=value)
    if unit in {"thang", "month", "months"}:
        return base_date + timedelta(days=30 * value)
    raise ValueError("Đơn vị thời gian không hợp lệ")


def _validate(target_date, today, max_days_ahead) -> str:
    if target_date < today:
        raise ValueError(
            f"Ngày {target_date.isoformat()} nằm trong quá khứ, "
            "không thể dùng cho dự báo"
        )

    if target_date > today + timedelta(days=max_days_ahead):
        raise ValueError(
            f"Ngày quá xa. Chỉ hỗ trợ dự báo tối đa {max_days_ahead} ngày tới"
        )

    return target_date.isoformat()

print(normalize_date("ngày mai"))
print(normalize_date("tomorrow"))
print(normalize_date("3 ngày nữa"))
print(normalize_date("in 2 weeks"))
print(normalize_date("2026-01-01"))
print(normalize_date("03/01/2026"))
