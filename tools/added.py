"""Stamp every product with `added` (when it first went on the site); the catalog shows the newest first.

Dates are kept in tools/added.json by sku, so they survive a rebuild of deals.js.
A new sku gets the current time. To move a product, edit its date in added.json and run again.
Runs automatically at the start of seo.py.
"""
import json
import re
from datetime import datetime
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
DATES = SITE / "tools" / "added.json"


def main():
    dates = json.loads(DATES.read_text(encoding="utf-8")) if DATES.exists() else {}
    now = datetime.now().strftime("%Y-%m-%dT%H:%M")
    new = []

    def date(sku):
        if sku not in dates:
            dates[sku] = now
            new.append(sku)
        return dates[sku]

    for name, pat, fmt in (
        ("products.js", r'(\{ sku: "([^"]+)",)(?: added: "[^"]*",)?', '{0} added: "{1}",'),
        ("deals.js", r'(    "sku": "([^"]+)",\n)(?:    "added": "[^"]*",\n)?', '{0}    "added": "{1}",\n'),
    ):
        f = SITE / name
        s = f.read_text(encoding="utf-8")
        t = re.sub(pat, lambda m: fmt.format(m.group(1), date(m.group(2))), s)
        if t != s:
            f.write_text(t, encoding="utf-8")
    DATES.write_text(json.dumps(dict(sorted(dates.items(), key=lambda x: x[1], reverse=True)), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if new:
        print("added: new products", ", ".join(new))


if __name__ == "__main__":
    main()
