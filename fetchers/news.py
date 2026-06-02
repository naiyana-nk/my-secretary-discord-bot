import feedparser
from datetime import datetime


FEEDS = {
    "Thailand": "https://www.bangkokpost.com/rss/data/topstories.xml",
    "World": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "Technology": "https://techcrunch.com/feed/",
    "Tech (The Verge)": "https://www.theverge.com/rss/index.xml",
}

MAX_ITEMS_PER_FEED = 3


def fetch_news() -> dict[str, list[dict]]:
    results = {}

    for category, url in FEEDS.items():
        try:
            feed = feedparser.parse(url)
            items = []

            for entry in feed.entries[:MAX_ITEMS_PER_FEED]:
                items.append({
                    "title": entry.get("title", "No title"),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                })

            results[category] = items

        except Exception as e:
            results[category] = [{"title": f"Error fetching feed: {e}", "link": "", "published": ""}]

    return results


if __name__ == "__main__":
    news = fetch_news()
    for category, items in news.items():
        print(f"\n📰 {category}")
        for item in items:
            print(f"  • {item['title']}")
            print(f"    {item['link']}")