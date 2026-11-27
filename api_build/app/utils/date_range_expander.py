"""
Date Range Expansion & Multi-Day Trip Planning
==============================================

Handles conversion of user input into date ranges:
- "Đi Đà Nẵng 3 ngày 2 đêm" → ["2026-06-10", "2026-06-11", "2026-06-12"]
- "Từ 10/6 đến 14/6" → ["2026-06-10", "2026-06-11", ..., "2026-06-14"]
- "Tuần sau đi Sa Pa" → 7 days starting next week

Author: Backend Engineering Team
Version: 1.0.0
"""

import re
import unicodedata
from datetime import datetime, timedelta, date
from typing import List, Optional, Tuple
#from utils.date_normalizer import normalize_date
from date_normalizer import normalize_date

def normalize_text(text: str) -> str:
    """Lowercase + remove Vietnamese accents for matching"""
    text = text.strip().lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return text

today = datetime.now().date()
def expand_date_range(
    start_date: str,
    end_date: Optional[str] = None,
    duration_days: Optional[int] = None,
    base_date: Optional[datetime] = None
) -> List[str]:
    """
    Expand a date range into a list of ISO-formatted dates.
    
    Args:
        start_date: Start date (normalized format)
        end_date: End date (optional, normalized format)
        duration_days: Number of days (optional, if end_date not provided)
        base_date: Reference date for relative calculations
    
    Returns:
        List of dates in YYYY-MM-DD format
    
    Raises:
        ValueError: Invalid date range
    
    Examples:
        >>> expand_date_range("2026-06-10", end_date="2026-06-12")
        ["2026-06-10", "2026-06-11", "2026-06-12"]
        
        >>> expand_date_range("2026-06-10", duration_days=3)
        ["2026-06-10", "2026-06-11", "2026-06-12"]
    """
    
    today = (base_date or datetime.now()).date()
    
    # Parse start date
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"Invalid start date format: {start_date}. Expected YYYY-MM-DD")
    
    # Determine end date
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"Invalid end date format: {end_date}. Expected YYYY-MM-DD")
    elif duration_days:
        if duration_days < 1:
            raise ValueError(f"Duration must be >= 1 day, got {duration_days}")
        end = start + timedelta(days=duration_days - 1)
    else:
        end = start
    
    # Validate range
    if end < start:
        raise ValueError(f"End date {end_date} is before start date {start_date}")
    
    # Generate date range
    date_list = []
    current = start
    while current <= end:
        date_list.append(current.isoformat())
        current += timedelta(days=1)
    
    return date_list


def parse_multiday_input(user_input: str) -> Tuple[Optional[str], Optional[str], Optional[int]]:
    """
    Parse user input to extract date range information.
    
    Handles patterns like:
    - "Đi Đà Nẵng 3 ngày 2 đêm"
    - "Từ 10/6 đến 14/6"
    - "Tuần sau đi Sa Pa"
    - "Hôm nay đến ngày mai"
    
    Returns:
        Tuple of (start_date_input, end_date_input, duration_days)
        where each component can be None if not extracted
    """
    
    text = normalize_text(user_input)
    
    # Pattern 1: "X ngày Y đêm" (X days Y nights)
    # E.g., "3 ngày 2 đêm"
    match_days = re.search(r"(\d+)\s*ngay", text)
    if match_days:
        days = int(match_days.group(1))
        # Look for start date in the same input
        # For now, assume starting from "today" or "tomorrow"
        if "mai" in text or "tomorrow" in text:
            return "tomorrow", None, days
        elif "hom nay" in text or "nay" in text or "today" in text:
            return today, None, days
        else:
            return today, None, days
    
    # Pattern 2: "Từ X đến Y" (From X to Y)
    # E.g., "Từ 10/6 đến 14/6" or "Từ hôm nay đến ngày kia"
    match_from_to = re.search(r"tu\s+(.+?)\s+den\s+(.+?)(?:\s|$)", text)
    if match_from_to:
        start_expr = match_from_to.group(1).strip()
        end_expr = match_from_to.group(2).strip()
        return start_expr, end_expr, None
    
    # Pattern 3: "X đến Y" (From X to Y, without "Từ")
    # E.g., "10/6 đến 14/6" or "hôm nay đến ngày mai"
    match_to = re.search(r"(.+?)\s+den\s+(.+?)(?:\s|$)", text)
    if match_to:
        start_expr = match_to.group(1).strip()
        end_expr = match_to.group(2).strip()
        return start_expr, end_expr, None
    
    # Pattern 4: Explicit date range "10/6-14/6"
    match_dash = re.search(r"(\d{1,2})/(\d{1,2})-(\d{1,2})/(\d{1,2})", text)
    if match_dash:
        start_day = int(match_dash.group(1))
        start_month = int(match_dash.group(2))
        end_day = int(match_dash.group(3))
        end_month = int(match_dash.group(4))
        # Assume current year
        year = datetime.now().year
        start_str = f"{start_day}/{start_month}/{year}"
        end_str = f"{end_day}/{end_month}/{year}"
        return start_str, end_str, None
    
    # No multi-day pattern found
    return None, None, None


def get_date_range_from_input(
    user_input: str,
    base_date: Optional[datetime] = None,
    max_days_ahead: int = 30
) -> List[str]:
    """
    High-level function to parse user input and return date range.
    
    Args:
        user_input: Raw user input (e.g., "Đi Đà Nẵng 3 ngày 2 đêm")
        base_date: Reference date for relative calculations
        max_days_ahead: Maximum number of days in the future
    
    Returns:
        List of dates in YYYY-MM-DD format
    
    Raises:
        ValueError: Invalid input format
    
    Examples:
        >>> dates = get_date_range_from_input("Đi Đà Nẵng 3 ngày 2 đêm")
        >>> print(len(dates))  # Output: 3
    """
    
    today = (base_date or datetime.now()).date()
    
    # Try to parse multi-day pattern
    start_input, end_input, duration = parse_multiday_input(user_input)
    
    if start_input:
        # Normalize start date
        try:
            start_normalized = normalize_date(start_input, base_date=base_date, max_days_ahead=max_days_ahead)
        except ValueError:
            raise ValueError(f"Could not parse start date: {start_input}")
        
        # Normalize end date if provided, otherwise use duration
        if end_input:
            try:
                end_normalized = normalize_date(end_input, base_date=base_date, max_days_ahead=max_days_ahead)
            except ValueError:
                raise ValueError(f"Could not parse end date: {end_input}")
            return expand_date_range(start_normalized, end_date=end_normalized)
        elif duration:
            return expand_date_range(start_normalized, duration_days=duration)
        else:
            # Single day
            return [start_normalized]
    else:
        # Try single date parsing
        try:
            single_date = normalize_date(user_input, base_date=base_date, max_days_ahead=max_days_ahead)
            return [single_date]
        except ValueError:
            raise ValueError(f"Could not parse date input: {user_input}")


if __name__ == "__main__":
    # Test cases
    print("Test 1: expand_date_range")
    dates = expand_date_range("2026-06-10", end_date="2026-06-12")
    print(f"  2026-06-10 to 2026-06-12 → {dates}")
    assert len(dates) == 3
    
    print("\nTest 2: expand_date_range with duration")
    dates = expand_date_range("2026-06-10", duration_days=3)
    print(f"  2026-06-10 for 3 days → {dates}")
    assert len(dates) == 3
    
    print("\nTest 3: parse_multiday_input")
    result = parse_multiday_input("Đi Đà Nẵng 3 ngày 2 đêm")
    print(f"  'Đi Đà Nẵng 3 ngày 2 đêm' → {result}")
    
    print("\nTest 4: parse_multiday_input with 'từ...đến'")
    result = parse_multiday_input("Từ 10/6 đến 14/6")
    print(f"  'Từ 10/6 đến 14/6' → {result}")
    
    print("\nTest 5: get_date_range_from_input")
    dates = get_date_range_from_input("3 ngày bắt đầu hôm nay")
    print(f"  '3 ngày bắt đầu hôm nay' → {len(dates)} days")
    
    print("\n✅ All tests passed!")
