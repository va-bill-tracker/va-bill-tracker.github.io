"""Download the state's bill files into data/. Needs Python 3.8 or newer, nothing else.

Every file is downloaded and checked before any is replaced, so a bad
download never leaves the site half updated.
"""
import csv, io, json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

SESSION = "20271"        # the year, then 1 for the regular session
REFRESH_MINUTES = 60     # shown in the footer. Match the schedule in .github/workflows/site.yml
FILES = {                # each file, and a column it must have
    "Bills": "Bill_id", "Summaries": "SUM_BILNO", "Sponsors": "BILL_NUMBER",
    "Members": "MBR_MBRNO", "History": "Bill_id", "Committees": "COM_COMNO",
    "CommitteeMembers": "CMB_COMNO", "SubCommittees": "SUBCOMMITTEE_NUMBER",
    "SubCommitteeMembers": "SUBCOMMITTEE_NUMBER",
}
BASE = os.environ.get("LIS_BASE", "https://lis.blob.core.windows.net/lisfiles/")
DATA = Path(__file__).resolve().parent.parent / "data"


def download(name):
    # The state's own pages spell the file names with different capitals.
    for spelling in (name.upper() + ".CSV", name + ".csv", name + ".CSV", name.lower() + ".csv"):
        request = urllib.request.Request(f"{BASE}{SESSION}/{spelling}", headers={"User-Agent": "virginia-bill-tracker"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=120) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                problem = e
            except OSError as e:
                problem = e
            if attempt == 2:
                sys.exit(f"{name}: {problem}")
            time.sleep(5 * (attempt + 1))
    sys.exit(f"{name}: not found on the state's site")


def rows(raw):
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    return text, list(csv.reader(io.StringIO(text, newline="")))


def main():
    csv.field_size_limit(10**9)
    fresh = {}
    try:
        same_session = json.loads((DATA / "updated.json").read_text()).get("session", SESSION) == SESSION
    except (OSError, ValueError):
        same_session = False
    for name, column in FILES.items():
        text, table = rows(download(name))
        if not table or column not in [c.strip() for c in table[0]]:
            sys.exit(f"{name}: this does not look like the right file")
        old = DATA / f"{name}.csv"
        before = len(rows(old.read_bytes())[1]) if old.exists() else 0
        if same_session and len(table) < before * 0.7:
            sys.exit(f"{name}: only {len(table)} rows, down from {before}. Keeping the old files.")
        fresh[name] = text
        print(f"{name:<22}{len(table) - 1:>8,} rows")
    for name, text in fresh.items():
        (DATA / f"{name}.csv").write_text(text, encoding="utf-8", newline="")
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (DATA / "updated.json").write_text(json.dumps({"updated": stamp, "refresh_minutes": REFRESH_MINUTES, "session": SESSION}) + "\n")


if __name__ == "__main__":
    main()
