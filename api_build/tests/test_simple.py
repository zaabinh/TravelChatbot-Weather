import sys
from rich import print as rprint

# đảm bảo import được app/
sys.path.insert(0, "app")

from services.travel_pipeline import get_travel_advice


def run_test(location: str, date_text: str):
    rprint("[bold cyan]====================================[/bold cyan]")
    rprint(f"[bold]Location:[/bold] {location}")
    rprint(f"[bold]Date input:[/bold] {date_text}")

    try:
        advice = get_travel_advice(location, date_text)

        rprint("[green]Summary:[/green]", advice.summary)
        rprint("[green]Comfort level:[/green]", advice.comfort_level)
        rprint("[yellow]Risks:[/yellow]", advice.risks)

        if advice.notes:
            rprint("[magenta]Notes:[/magenta]", advice.notes)

        rprint("[blue]Recommended activities:[/blue]")
        for a in advice.recommended_activities:
            rprint("  -", a)

        if advice.avoid_activities:
            rprint("[red]Avoid activities:[/red]")
            for a in advice.avoid_activities:
                rprint("  -", a)

        rprint("[cyan]Travel tips:[/cyan]")
        for t in advice.travel_tips:
            rprint("  -", t)

    except Exception as e:
        rprint("[bold red]ERROR:[/bold red]", str(e))


def main():
    """
    Test cases sát thực tế Việt Nam:
    - biển
    - cao nguyên / miền núi
    - đô thị
    - ngày tương đối (VN)
    """
    test_cases = [
        # Coastal
        ("Khánh Hòa", "ngày mai"),
        ("Đà Nẵng", "2026-10-15"),

        # Highland / mountainous
        ("Gia Lai", "ngay kia"),
        ("Lâm Đồng", "tuan sau"),
        ("Hà Giang", "thang sau"),

        # Urban
        ("TP. Hồ Chí Minh", "15/09/2026"),
        ("Hà Nội", "hom nay"),
        ("Cần Thơ", "2026-04-20"),
    ]

    for location, date_text in test_cases:
        run_test(location, date_text)


if __name__ == "__main__":
    main()
