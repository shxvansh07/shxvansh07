"""Refresh public practice stats independently, preserving previous cards on errors."""
from datetime import datetime, timedelta, timezone
import json
import hashlib
from pathlib import Path
import re
from cards import render
import time
from urllib.request import Request, urlopen

def fetch(url, query=None):
    headers = {"User-Agent": "Mozilla/5.0 (compatible; shxvansh07-profile)"}
    data = None
    if query:
        headers.update({"Content-Type": "application/json", "Referer": "https://leetcode.com/u/ShX_malik/"})
        data = json.dumps({"query": query}).encode()
    with urlopen(Request(url, data, headers), timeout=20) as response:
        return json.load(response)

def leetcode():
    query = '{matchedUser(username:"ShX_malik"){submitStatsGlobal{acSubmissionNum{difficulty count}}}}'
    user = fetch("https://leetcode.com/graphql/", query)["data"]["matchedUser"]
    counts = {x["difficulty"]: int(x["count"]) for x in user["submitStatsGlobal"]["acSubmissionNum"]}
    levels = ("Easy", "Medium", "Hard")
    if counts["All"] != sum(counts[k] for k in levels) or not counts["All"]:
        raise ValueError("Incomplete difficulty totals")
    return counts["All"], [counts[k] for k in levels]

def codeforces():
    response = fetch("https://codeforces.com/api/user.status?handle=shX_malik")
    if response["status"] != "OK" or not response["result"]:
        raise ValueError("Missing submission history")
    accepted = [s["problem"] for s in response["result"] if s.get("verdict") == "OK"]
    solved = {(p.get("contestId", p.get("problemsetName")), p["index"]) for p in accepted}
    if not solved:
        raise ValueError("No accepted submissions returned")
    best = max((p.get("rating", 0) for p in accepted), default=0)
    return len(solved), (len(accepted), len(response["result"]), best)

if __name__ == "__main__":
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y")
    readme = Path("README.md")
    body = readme.read_text()
    failed = []
    for source in (leetcode, codeforces):
        for attempt in range(3):
            try:
                stats = source()
                break
            except Exception as exc:
                if attempt == 2:
                    print(f"::warning::{source.__name__} unchanged ({type(exc).__name__})")
                else:
                    time.sleep(4 * (attempt + 1))
        else:
            failed.append(source.__name__)
            continue
        render(source.__name__, *stats, today)

        asset = f"assets/{source.__name__}-stats.svg"
        version = hashlib.sha256(Path(asset).read_bytes()).hexdigest()[:16]
        url = f"https://raw.githubusercontent.com/shxvansh07/shxvansh07/main/{asset}?v={version}"
        body, changes = re.subn(r'src="[^"]*' + re.escape(asset) + r'(?:[?][^"]*)?"',
                                f'src="{url}"', body)
        if changes != 1:
            raise ValueError(f"Expected one README card for {asset}")
    readme.write_text(body)
    if failed:
        raise SystemExit("Kept previous data for " + ", ".join(failed))
