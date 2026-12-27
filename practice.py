import json
from pathlib import Path

from analyze import analyze, response, status

c = json.loads(Path(__file__).with_name("example.json").read_text())
rows = response(c, [c])
report = analyze(c, rows)
assert "+40.00 (+18.2%)" in report and "only 2 open" in report
assert status({"booking_status": "Booked (Check-In)"}) == "booked"
assert status({"booking_status": "", "unbookable": True}) == "blocked"
for bad in [rows + rows[:1], [], rows[1:]]:
    try:
        analyze(c, bad)
    except ValueError:
        continue
    raise AssertionError("Incomplete calendar accepted")
for bad in [dict(c, id="other"), dict(c, currency="USD"), dict(c, pms="other"), [c, c]]:
    try:
        response(c, bad)
    except ValueError:
        continue
    raise AssertionError("Mismatched response accepted")
print(report)
