import requests
from datetime import datetime


# Full official Thai public holidays 2026
THAI_HOLIDAYS_2026 = [
    {"date": "2026-01-01", "name": "New Year's Day"},
    {"date": "2026-01-02", "name": "Special Public Holiday (New Year bridge)"},
    {"date": "2026-03-03", "name": "Makha Bucha Day 🕯️ (alcohol ban)"},
    {"date": "2026-04-06", "name": "Chakri Memorial Day"},
    {"date": "2026-04-13", "name": "Songkran Festival 💦"},
    {"date": "2026-04-14", "name": "Songkran Festival 💦"},
    {"date": "2026-04-15", "name": "Songkran Festival 💦"},
    {"date": "2026-05-01", "name": "National Labour Day"},
    {"date": "2026-05-04", "name": "Coronation Day"},
    {"date": "2026-05-11", "name": "Royal Ploughing Ceremony"},
    {"date": "2026-05-31", "name": "Visakha Bucha Day 🕯️ (alcohol ban)"},
    {"date": "2026-06-01", "name": "Substitute for Visakha Bucha Day"},
    {"date": "2026-06-03", "name": "H.M. Queen Suthida's Birthday 👑"},
    {"date": "2026-07-28", "name": "H.M. King Vajiralongkorn's Birthday 👑"},
    {"date": "2026-07-29", "name": "Asarnha Bucha Day 🕯️ (alcohol ban)"},
    {"date": "2026-07-30", "name": "Khao Phansa Day (Buddhist Lent begins)"},
    {"date": "2026-08-12", "name": "H.M. Queen Sirikit's Birthday / Mother's Day"},
    {"date": "2026-10-13", "name": "King Rama IX Memorial Day"},
    {"date": "2026-10-23", "name": "Chulalongkorn Day"},
    {"date": "2026-12-05", "name": "Father's Day / King Bhumibol's Birthday"},
    {"date": "2026-12-07", "name": "Substitute for Father's Day"},
    {"date": "2026-12-10", "name": "Constitution Day"},
    {"date": "2026-12-31", "name": "New Year's Eve"},
]

# US holidays via Nager.Date (for reference)
US_COUNTRY_CODE = "US"


def fetch_us_holidays() -> list[dict]:
    try:
        year = datetime.now().year
        url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{US_COUNTRY_CODE}"
        response = requests.get(url)
        response.raise_for_status()
        return [{"date": h["date"], "name": h["name"], "country": "US"} for h in response.json()]
    except Exception as e:
        print(f"Error fetching US holidays: {e}")
        return []


def fetch_holidays() -> dict:
    today = datetime.now()

    results = {
        "today": [],
        "upcoming": [],  # next 7 days
    }

    # Thai holidays
    for holiday in THAI_HOLIDAYS_2026:
        holiday_date = datetime.strptime(holiday["date"], "%Y-%m-%d")
        days_diff = (holiday_date.date() - today.date()).days

        entry = {
            "name": holiday["name"],
            "date": holiday["date"],
            "country": "TH",
            "days_until": days_diff,
        }

        if days_diff == 0:
            results["today"].append(entry)
        elif 1 <= days_diff <= 7:
            results["upcoming"].append(entry)

    # US holidays
    for holiday in fetch_us_holidays():
        holiday_date = datetime.strptime(holiday["date"], "%Y-%m-%d")
        days_diff = (holiday_date.date() - today.date()).days

        entry = {
            "name": holiday["name"],
            "date": holiday["date"],
            "country": "US",
            "days_until": days_diff,
        }

        if days_diff == 0:
            results["today"].append(entry)
        elif 1 <= days_diff <= 7:
            results["upcoming"].append(entry)

    # Sort upcoming by date
    results["upcoming"].sort(key=lambda x: x["days_until"])

    return results


if __name__ == "__main__":
    holidays = fetch_holidays()

    if holidays["today"]:
        print("🎉 Today's Holidays")
        for h in holidays["today"]:
            print(f"  • [{h['country']}] {h['name']}")
    else:
        print("📅 No public holidays today")

    if holidays["upcoming"]:
        print("\n📅 Upcoming Holidays (next 7 days)")
        for h in holidays["upcoming"]:
            print(f"  • [{h['country']}] {h['name']} — {h['date']} (in {h['days_until']} day{'s' if h['days_until'] > 1 else ''})")
    else:
        print("📅 No upcoming holidays in the next 7 days")