from bs4 import BeautifulSoup
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from tbdsux_parser import MAIN_URL, table_parser

PHT = timezone(timedelta(hours=8))
OUTPUT = Path("_site/data")

def events(url, monthly=False):
    with urlopen(Request(url, headers={"User-Agent": "Earthquake-PR research prototype"}), timeout=25) as response:
        soup = BeautifulSoup(response.read(), "html.parser")
    for table in soup.find_all("table"):
        if table.find("table"):
            continue
        headings = table.find("tr")
        if headings is None or len(headings.find_all("th")) < 6:
            continue
        parsed = table_parser(table, except_first_td=monthly)
        features = [feature for row in parsed["data"] if (feature := normalize(row))]
        if features:
            return features
    raise ValueError(f"No earthquake rows parsed from {url}")

def normalize(row):
    items = [value for key, value in row.items() if key != "Link"]
    if len(items) != 6:
        return None
    stamp, lat, lon, depth, mag, place = items
    try:
        date = datetime.strptime(" ".join(stamp.split()), "%d %B %Y - %I:%M %p")
        time = date.replace(tzinfo=PHT).astimezone(timezone.utc).isoformat()
        lat, lon, depth, mag = map(float, (lat, lon, depth, mag))
    except ValueError:
        return None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180 and 0 <= depth <= 800 and 0 <= mag <= 10):
        return None
    link = row.get("Link", "")
    parsed = urlparse(link)
    if parsed.scheme != "https" or parsed.netloc != urlparse(MAIN_URL).netloc:
        link = ""
    bulletin = re.search(r"/(\d{4}_\d{4}_\d{4,6})(?:_B\d+)?\.html$", link, re.I)
    event_id = bulletin[1] if bulletin else f"{time}_{lat}_{lon}"
    return {"type": "Feature", "id": "phivolcs-" + event_id,
            "geometry": {"type": "Point", "coordinates": [lon, lat, -depth]},
            "properties": {"time": time, "mag": mag, "depth": depth, "flynn_region": place,
                           "source_catalog": "PHIVOLCS", "source_url": link}}

def monthly(year, month):
    title = datetime(year, month, 1).strftime("%B")
    return events(f"{MAIN_URL}EQLatest-Monthly/{year}/{year}_{title}.html", monthly=True)

def save(name, features, timestamp):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    payload = {"type": "FeatureCollection", "source": "PHIVOLCS",
               "fetched_at": timestamp.isoformat(), "features": features}
    (OUTPUT / name).write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False), encoding="utf-8")

def main():
    now = datetime.now(timezone.utc)
    local = now.astimezone(PHT)
    start = now - timedelta(days=30)
    cursor = start.astimezone(PHT).replace(day=1)
    combined = {}
    while (cursor.year, cursor.month) < (local.year, local.month):
        for feature in monthly(cursor.year, cursor.month):
            combined[feature["id"]] = feature
        cursor = (cursor + timedelta(days=32)).replace(day=1)
    for feature in events(MAIN_URL):
        combined[feature["id"]] = feature
    recent = [event for event in combined.values()
              if datetime.fromisoformat(event["properties"]["time"]) >= start]
    save("latest.json", sorted(recent, key=lambda event: event["properties"]["time"], reverse=True), now)
    try:
        archive = monthly(2022, 7)
    except (OSError, ValueError, IndexError) as error:
        print(f"::warning::July 2022 archive unavailable: {error}")
    else:
        save("2022-07.json", archive, now)

if __name__ == "__main__":
    main()
