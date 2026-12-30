"""Refresh public practice stats independently, preserving stale rows on errors."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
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
    return counts["All"], " · ".join(f"{counts[k]} {k}" for k in levels)

def codeforces():
    response = fetch("https://codeforces.com/api/user.status?handle=shX_malik")
    if response["status"] != "OK" or not response["result"]:
        raise ValueError("Missing submission history")
    accepted = [s["problem"] for s in response["result"] if s.get("verdict") == "OK"]
    solved = {(p.get("contestId", p.get("problemsetName")), p["index"]) for p in accepted}
    if not solved:
        raise ValueError("No accepted submissions returned")
    best = max((p.get("rating", 0) for p in accepted), default=0)
    detail = f"{len(accepted)} accepted submissions"
    if best:
        detail += f" · Highest problem rating {best}"
    return len(solved), detail

if __name__ == "__main__":
    path = Path("README.md")
    lines = path.read_text().splitlines()
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y")
    for source in (leetcode, codeforces):
        marker = f"<!--{source.__name__}-->"
        index, = [i for i, line in enumerate(lines) if marker in line]
        for attempt in range(3):
            try:
                count, detail = source()
                lines[index] = lines[index].split(marker)[0] + marker + f" **{count}** | {detail} | {today} |"
                print(source.__name__, count, detail)
                break
            except Exception as exc:
                if attempt == 2:
                    print(f"::warning::{source.__name__} unchanged ({type(exc).__name__})")
                else:
                    time.sleep(4 * (attempt + 1))
    path.write_text("\n".join(lines) + "\n")
