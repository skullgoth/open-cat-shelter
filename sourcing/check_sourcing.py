"""Check every local sourcing workbook (.xlsx) against the generic shopping list.

Run from the repository root:  python3 sourcing/check_sourcing.py
Exit code 1 if any problem is found.
"""
import datetime
import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from sheets import columns, read_rows  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BUILDS = {"c1-r1.1-p1": os.path.join(HERE, "..", "prototype", "p1", "shopping-list.xlsx")}
COLUMNS = ["key", "qty", "store", "product", "store_ref", "url", "pack", "unit_price",
           "currency", "checked_on", "status", "notes"]
STATUS = {"verified", "listed", "substitute", "missing"}
FOLDER = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
CURRENCY = re.compile(r"^[A-Z]{3}$")

errors = []


def err(where, msg):
    errors.append(f"{where}: {msg}")


for build, generic in BUILDS.items():
    keys = [r["key"] for r in read_rows(generic)]
    for path in sorted(glob.glob(os.path.join(HERE, "*", f"{build}.xlsx"))):
        folder = os.path.basename(os.path.dirname(path))
        where = os.path.relpath(path, os.path.join(HERE, ".."))
        if folder != "_template" and not FOLDER.match(folder):
            err(where, f"folder name '{folder}' is not language-COUNTRY, e.g. fr-FR")
        if folder != "_template" and not os.path.exists(os.path.join(os.path.dirname(path), "README.md")):
            err(where, "folder has no README.md")
        if columns(path) != COLUMNS:
            err(where, f"columns must be exactly: {','.join(COLUMNS)}")
            continue
        seen = []
        for n, r in enumerate(read_rows(path), 2):
            r = {k: str(v).strip() for k, v in r.items()}
            line = f"{where}:{n}"
            seen.append(r["key"])
            if r["key"] not in keys:
                err(line, f"unknown key '{r['key']}'")
            if folder == "_template":
                continue
            if r["status"] not in STATUS:
                err(line, f"status must be one of {sorted(STATUS)}")
            if r["status"] != "missing" and not (r["store_ref"] or r["url"]):
                err(line, "needs store_ref or url unless status is missing")
            if r["status"] == "verified" and not r["unit_price"]:
                err(line, "verified needs unit_price")
            if r["unit_price"]:
                try:
                    float(r["unit_price"])
                except ValueError:
                    err(line, "unit_price must be a number with a decimal point, no symbol")
                if not CURRENCY.match(r["currency"]):
                    err(line, "currency must be an ISO 4217 code, e.g. EUR")
            if r["currency"] and not CURRENCY.match(r["currency"]):
                err(line, "currency must be an ISO 4217 code, e.g. EUR")
            if r["checked_on"]:
                try:
                    datetime.date.fromisoformat(r["checked_on"])
                except ValueError:
                    err(line, "checked_on must be YYYY-MM-DD")
            if r["url"] and not r["url"].startswith("https://"):
                err(line, "url must start with https://")
            if re.search(r"[?&](utm_|aff|ref=|tag=)", r["url"]):
                err(line, "remove tracking or affiliate parameters from url")
        for k in keys:
            if seen.count(k) != 1:
                err(where, f"key {k} appears {seen.count(k)} times (must be once)")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("sourcing: all local lists match the generic list")
