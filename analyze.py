"""Read a local calendar or request a PriceLabs price preview. No write routes."""

import argparse
import json
import math
import os
import re
import urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def window(c):
    if not all(
        isinstance(c.get(k), str) and c[k].strip()
        for k in ["id", "pms", "currency", "from", "to"]
    ) or not re.fullmatch("[A-Z]{3}", c["currency"]):
        raise ValueError("Check listing ID, PMS, currency and dates.")
    first, last = date.fromisoformat(c["from"]), date.fromisoformat(c["to"])
    days = (last - first).days + 1
    if type(c.get("stay")) != int or not 1 <= c["stay"] <= days <= 90:
        raise ValueError("Select 1 to 90 nights and a stay within the window.")
    return [(first + timedelta(days=i)).isoformat() for i in range(days)]


def response(c, payload):
    if isinstance(payload, list) and len(payload) == 1:
        payload = payload[0]
    if (
        not isinstance(payload, dict)
        or payload.get("error")
        or str(payload.get("id") or payload.get("listing_id")) != c["id"]
        or payload.get("pms", payload.get("pms_name", c["pms"])) != c["pms"]
        or payload.get("currency") != c["currency"]
    ):
        raise ValueError("PriceLabs error or account, listing or currency mismatch.")
    arrays = [
        v
        for v in payload.values()
        if isinstance(v, list) and v and isinstance(v[0], dict) and "date" in v[0]
    ]
    if len(arrays) != 1:
        raise ValueError(
            "Expected one daily calendar. Check access, sync and the returned format."
        )
    return arrays[0]


def fetch(c):
    window(c)
    if date.fromisoformat(c["from"]) < date.today():
        raise ValueError("Use current or future dates for API requests.")
    key = os.environ.get("PRICELABS_API_KEY")
    if not key:
        raise ValueError("Set PRICELABS_API_KEY privately or use a file.")
    data = dict(
        listings=[
            dict(
                id=c["id"],
                pms=c["pms"],
                dateFrom=c["from"],
                dateTo=c["to"],
                reason=True,
            )
        ]
    )
    req = urllib.request.Request(
        "https://api.pricelabs.co/v1/listing_prices",
        json.dumps(data).encode(),
        {
            "X-API-Key": key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.build_opener(NoRedirect).open(req, timeout=300) as r:
        return response(c, json.load(r))


def number(x):
    if type(x) not in (int, float, str):
        return None
    try:
        n = float(x)
    except ValueError:
        return None
    return n if math.isfinite(n) and n > 0 else None


def status(row):
    value = row.get("booking_status")
    if not isinstance(value, str):
        return "unknown"
    s = value.strip().lower()
    if s.startswith("booked"):
        return "booked"
    if s == "blocked":
        return "blocked"
    flag = str(row.get("unbookable", False)).lower()
    if flag in ("true", "1"):
        return "blocked"
    return (
        "open"
        if s in ("", "available", "open") and flag in ("false", "0")
        else "unknown"
    )


def analyze(c, rows):
    dates = window(c)
    if not isinstance(rows, list) or not all(isinstance(v, dict) for v in rows):
        raise ValueError("Expected a list of nights.")
    bydate = {r.get("date"): r for r in rows}
    if len(rows) != len(bydate) or set(bydate) != set(dates):
        raise ValueError(
            "Missing, duplicate or unexpected night. Check the inclusive date range."
        )
    rows = [bydate[d] for d in dates]
    states = [status(r) for r in rows]
    out = [
        f"PriceLabs review | {c['id']} / {c['pms']} | {c['currency']}",
        "   ".join(f"{n} {k}" for k, n in Counter(states).items()),
    ]

    def show(n):
        return f"{n:.2f}" if n else "?"

    notes = []
    for i, r in enumerate(rows):
        state = states[i]
        price, user, market, minimum = [
            number(r.get(k)) for k in ["price", "user_price", "market", "min_stay"]
        ]
        if minimum and not minimum.is_integer():
            minimum = None
        diff = (
            f"{user - price:+.2f} ({(user / price - 1) * 100:+.1f}%)"
            if price and user and state == "open"
            else "?"
        )
        marketgap = (
            f"{(user / market - 1) * 100:+.1f}%"
            if user and market and state == "open"
            else "?"
        )
        out.append(
            f"{dates[i]} | {state} | recommended {show(price)} | last PMS price {show(user)} | difference {diff} | market {show(market)} | vs market {marketgap} | minimum {int(minimum) if minimum else '?'}"
        )
        if state != "open":
            continue
        gap = 0
        for item in states[i:]:
            if item != "open":
                break
            gap += 1
        if i == 0:
            if minimum and minimum > c["stay"]:
                notes.append(
                    f"Arrival requires {int(minimum)} nights. The requested {c['stay']} nights fail the minimum stay rule."
                )
            elif not minimum:
                notes.append("Arrival minimum unknown.")
            if gap < c["stay"]:
                notes.append("Some requested nights are unavailable or unverified.")
        if (
            minimum
            and minimum > gap
            and i + gap < len(rows)
            and states[i + gap] in ("blocked", "booked")
        ):
            notes.append(
                f"{dates[i]} has only {gap} open night(s) before a {states[i + gap]} night. Check the minimum before pricing."
            )
    if states[0] != "open":
        notes.append("Requested arrival is unavailable or unverified.")
    return "\n".join(
        out
        + notes
        + [
            "? means unknown or inapplicable. Confirm restrictions, overrides and the current guest-facing price with the property calendar. No changes made."
        ]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    try:
        c = json.loads(args.file.read_text(encoding="utf-8"))
        print(analyze(c, fetch(c) if args.live else c["data"]))
    except urllib.error.HTTPError as err:
        raise SystemExit(
            "PriceLabs returned HTTP "
            + str(err.code)
            + ". Check access and usage limits."
        )
    except Exception as err:
        raise SystemExit(
            str(err)
            if type(err) == ValueError
            else "No analysis. Check input and connection. " + type(err).__name__
        )
