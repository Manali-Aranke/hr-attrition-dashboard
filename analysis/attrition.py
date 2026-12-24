"""Attrition by staff group, measured as a rate.

Run from the repo folder:  python analysis/attrition.py
Needs Python 3.8 or later and nothing else.
Reads  data/hr-sample.csv
Writes outputs/attrition-by-<view>.csv, outputs/count-vs-rate.csv,
       outputs/focus-group.csv, outputs/summary.md and outputs/dashboard.html
"""
import csv
import html
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "hr-sample.csv")
OUT = os.path.join(ROOT, "outputs")
SMALL_GROUP = 50  # groups below this size get a warning next to their rate


def age_band(row):
    a = int(row["age"])
    if a < 25:
        return "Under 25"
    if a < 35:
        return "25 to 34"
    if a < 45:
        return "35 to 44"
    if a < 55:
        return "45 to 54"
    return "55 and over"


def tenure_band(row):
    y = int(row["years_at_company"])
    if y <= 1:
        return "0 to 1 year"
    if y <= 4:
        return "2 to 4 years"
    if y <= 9:
        return "5 to 9 years"
    return "10 years or more"


def income_band(row):
    m = int(row["monthly_income"])
    if m < 3000:
        return "Under 3,000"
    if m < 6000:
        return "3,000 to 5,999"
    if m < 10000:
        return "6,000 to 9,999"
    return "10,000 or more"


# (file name, heading, how to read the group from a row)
VIEWS = [
    ("age-band", "Age band", age_band),
    ("job-role", "Job role", lambda r: r["job_role"]),
    ("department", "Department", lambda r: r["department"]),
    ("marital-status", "Marital status", lambda r: r["marital_status"]),
    ("education", "Education", lambda r: r["education"]),
    ("gender", "Gender", lambda r: r["gender"]),
    ("overtime", "Works overtime", lambda r: r["overtime"]),
    ("years-at-company", "Years at company", tenure_band),
    ("monthly-income", "Monthly income", income_band),
    ("business-travel", "Business travel", lambda r: r["business_travel"]),
]
# the five views the first (Excel) version of the dashboard also had
FIRST_VERSION = ["age-band", "job-role", "department", "marital-status", "education"]


def load():
    with io.open(DATA, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def by_group(rows, key):
    """One line per group: staff, leavers, rate and share of all leavers."""
    staff, leavers = {}, {}
    for r in rows:
        g = key(r)
        staff[g] = staff.get(g, 0) + 1
        if r["attrition"] == "Yes":
            leavers[g] = leavers.get(g, 0) + 1
    all_leavers = sum(leavers.values())
    table = []
    for g in staff:
        lv = leavers.get(g, 0)
        table.append({
            "group": g,
            "staff": staff[g],
            "leavers": lv,
            "rate_pct": round(100.0 * lv / staff[g], 1),
            "share_of_leavers_pct": round(100.0 * lv / all_leavers, 1),
            "small_group": "yes" if staff[g] < SMALL_GROUP else "",
        })
    table.sort(key=lambda t: (-t["rate_pct"], t["group"]))
    return table


def focus_group(rows):
    """Entry-level staff who work overtime: the group to start with."""
    grp = [r for r in rows if r["overtime"] == "Yes" and r["job_level"] == "1"]
    lv = sum(1 for r in grp if r["attrition"] == "Yes")
    all_lv = sum(1 for r in rows if r["attrition"] == "Yes")
    return {
        "group": "Job level 1 and works overtime",
        "staff": len(grp),
        "share_of_staff_pct": round(100.0 * len(grp) / len(rows), 1),
        "leavers": lv,
        "rate_pct": round(100.0 * lv / len(grp), 1),
        "share_of_leavers_pct": round(100.0 * lv / all_lv, 1),
    }


def write_csv(name, table):
    path = os.path.join(OUT, name)
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def run_tests(rows, tables):
    """Each test is (name, expected, actual, passed)."""
    leavers = sum(1 for r in rows if r["attrition"] == "Yes")
    ids = [r["employee_id"] for r in rows]
    age = tables["age-band"]
    by_count = max(age, key=lambda t: t["leavers"])
    by_rate = age[0]
    js = sum(int(r["job_satisfaction"]) for r in rows) / len(rows)
    tests = [
        ("T1 One row per employee", "1470 rows, 1470 ids", "%d rows, %d ids" % (len(rows), len(set(ids)))),
        ("T2 Leavers and overall rate", "237 leavers, 16.1%", "%d leavers, %.1f%%" % (leavers, 100.0 * leavers / len(rows))),
        ("T3 Every view adds up to all staff", "10 of 10", "%d of 10" % sum(1 for t in tables.values() if sum(x["staff"] for x in t) == len(rows))),
        ("T4 Every view adds up to all leavers", "10 of 10", "%d of 10" % sum(1 for t in tables.values() if sum(x["leavers"] for x in t) == leavers)),
        ("T5 No group without a label", "0 blank", "%d blank" % sum(1 for t in tables.values() for x in t if not str(x["group"]).strip())),
        ("T6 Highest age band by count", "25 to 34 (112 leavers)", "%s (%d leavers)" % (by_count["group"], by_count["leavers"])),
        ("T7 Highest age band by rate", "Under 25 (39.2%)", "%s (%.1f%%)" % (by_rate["group"], by_rate["rate_pct"])),
        ("T8 Average job satisfaction", "2.63 of 4", "%.2f of 4" % js),
        ("T9 Focus group size and rate", "156 staff, 82 leavers, 52.6%", "%(staff)d staff, %(leavers)d leavers, %(rate_pct).1f%%" % focus_group(rows)),
    ]
    return [(n, e, a, e == a) for n, e, a in tests]


def count_vs_rate(tables):
    """For the first version's views: which group tops a count, which tops a rate."""
    out = []
    for key in FIRST_VERSION:
        t = tables[key]
        head = [h for f, h, _ in VIEWS if f == key][0]
        c = max(t, key=lambda x: x["leavers"])
        r = t[0]
        out.append({
            "view": head,
            "top_by_count": "%s (%d leavers)" % (c["group"], c["leavers"]),
            "rate_of_that_group_pct": c["rate_pct"],
            "top_by_rate": "%s (%.1f%%, %d of %d)" % (r["group"], r["rate_pct"], r["leavers"], r["staff"]),
            "same_group": "yes" if c["group"] == r["group"] else "no",
        })
    return out


def write_summary(rows, tables, tests, cvr):
    leavers = sum(1 for r in rows if r["attrition"] == "Yes")
    lines = ["# Results", "",
             "%d staff, %d leavers, attrition rate %.1f%%." % (len(rows), leavers, 100.0 * leavers / len(rows)), "",
             "## Count against rate", "",
             "| View | Top group by count | Its rate | Top group by rate | Same group |",
             "|---|---|---|---|---|"]
    for c in cvr:
        lines.append("| %s | %s | %.1f%% | %s | %s |" % (c["view"], c["top_by_count"], c["rate_of_that_group_pct"], c["top_by_rate"], c["same_group"]))
    fg = focus_group(rows)
    lines += ["", "## Where to start", "",
              "%s: %d staff (%.1f%% of all staff), %d leavers, rate %.1f%%, %.1f%% of all leavers."
              % (fg["group"], fg["staff"], fg["share_of_staff_pct"], fg["leavers"], fg["rate_pct"], fg["share_of_leavers_pct"])]
    for f, head, _ in VIEWS:
        lines += ["", "## %s" % head, "", "| Group | Staff | Leavers | Rate | Share of leavers |", "|---|---|---|---|---|"]
        for t in tables[f]:
            note = " (small group)" if t["small_group"] else ""
            lines.append("| %s%s | %d | %d | %.1f%% | %.1f%% |" % (t["group"], note, t["staff"], t["leavers"], t["rate_pct"], t["share_of_leavers_pct"]))
    lines += ["", "## Tests", "", "| Test | Expected | Actual | Result |", "|---|---|---|---|"]
    for n, e, a, ok in tests:
        lines.append("| %s | %s | %s | %s |" % (n, e, a, "Pass" if ok else "FAIL"))
    with io.open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


CSS = """
*{box-sizing:border-box}body{margin:0;background:#fbf8f1;color:#102f27;font:16px/1.45 Segoe UI,Arial,sans-serif}
.w{max-width:1180px;margin:0 auto;padding:28px 28px 36px}
h1{margin:0;font-size:30px}.sub{margin:6px 0 22px;color:#44584f}
.k{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-bottom:22px}
.k div{background:#185844;color:#fff;border-radius:10px;padding:14px 16px}.k b{display:block;font-size:30px;line-height:1.1}.k span{font-size:14px;color:#d6e3d8}
.g{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.c{background:#fff;border:1px solid #d9d2c1;border-radius:10px;padding:16px 18px}
.c h2{margin:0 0 10px;font-size:18px}.c p{margin:10px 0 0;font-size:14px;color:#44584f}
.r{display:grid;grid-template-columns:11.5em 1fr 9.5em;gap:10px;align-items:center;font-size:14.5px;margin:5px 0}
.t{height:16px;background:#e6e9df;border-radius:3px;overflow:hidden}.t i{display:block;height:100%;background:#78947f;border-radius:3px}
.r.top .t i{background:#185844}.r.top .n{font-weight:700}.v{font-variant-numeric:tabular-nums}.v b{font-weight:700}
table{border-collapse:collapse;width:100%;font-size:14.5px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #e3dccb}th{color:#6f5325;font-size:13px;text-transform:uppercase;letter-spacing:.04em}
.no{color:#9a3412;font-weight:700}.wide{grid-column:1/-1}.foot{margin-top:18px;font-size:13.5px;color:#44584f}
"""


def bars(table):
    mx = max(t["rate_pct"] for t in table) or 1
    out = []
    for i, t in enumerate(table):
        out.append('<div class="r%s"><span class="n">%s</span><span class="t"><i style="width:%.1f%%"></i></span>'
                   '<span class="v"><b>%.1f%%</b> %d of %d</span></div>'
                   % (" top" if i == 0 else "", html.escape(str(t["group"])), 100.0 * t["rate_pct"] / mx, t["rate_pct"], t["leavers"], t["staff"]))
    return "".join(out)


def write_dashboard(rows, tables, tests, cvr):
    leavers = sum(1 for r in rows if r["attrition"] == "Yes")
    js = sum(int(r["job_satisfaction"]) for r in rows) / len(rows)
    age = sum(int(r["age"]) for r in rows) / len(rows)
    passed = sum(1 for t in tests if t[3])
    p = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         "<title>HR attrition dashboard</title><style>%s</style></head><body><div class=\"w\">" % CSS,
         "<h1>HR attrition dashboard</h1>",
         '<p class="sub">Who leaves, measured as a rate. IBM\'s public HR sample: %s staff, made-up people.</p>' % format(len(rows), ","),
         '<div class="k"><div><b>%s</b><span>Staff</span></div><div><b>%d</b><span>Leavers</span></div><div><b>%.1f%%</b><span>Attrition rate</span></div>'
         '<div><b>%.2f</b><span>Job satisfaction, of 4</span></div><div><b>%.0f</b><span>Average age</span></div></div>' % (format(len(rows), ","), leavers, 100.0 * leavers / len(rows), js, age),
         '<div class="g">']
    p.append('<div class="c wide"><h2>The largest group tops a count. The rate shows where the risk is.</h2><table><tr><th>View</th><th>Top by count</th><th>Its rate</th><th>Top by rate</th><th>Same group</th></tr>')
    for c in cvr:
        p.append('<tr><td>%s</td><td>%s</td><td>%.1f%%</td><td>%s</td><td class="%s">%s</td></tr>'
                 % (c["view"], html.escape(c["top_by_count"]), c["rate_of_that_group_pct"], html.escape(c["top_by_rate"]), "" if c["same_group"] == "yes" else "no", c["same_group"].capitalize()))
    p.append("</table></div>")
    fg = focus_group(rows)
    p.append('<div class="c wide"><h2>Where to start</h2><p style="margin:0;font-size:16px;color:#102f27">Entry-level staff who work overtime: <b>%d people</b>, %.1f%% of all staff. <b>%.1f%% of them left</b>, and they are %.1f%% of all leavers.</p></div>'
             % (fg["staff"], fg["share_of_staff_pct"], fg["rate_pct"], fg["share_of_leavers_pct"]))
    for f, head, _ in VIEWS:
        if f in ("gender", "business-travel"):
            continue
        p.append('<div class="c"><h2>%s</h2>%s</div>' % (head, bars(tables[f])))
    p.append("</div>")
    p.append('<p class="foot">Rate = leavers in the group divided by staff in the group. Tests: %d of %d pass. Built by analysis/attrition.py.</p></div></body></html>' % (passed, len(tests)))
    with io.open(os.path.join(OUT, "dashboard.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(p))


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = load()
    tables = {f: by_group(rows, key) for f, _, key in VIEWS}
    for f, _, _ in VIEWS:
        write_csv("attrition-by-%s.csv" % f, tables[f])
    cvr = count_vs_rate(tables)
    write_csv("count-vs-rate.csv", cvr)
    write_csv("focus-group.csv", [focus_group(rows)])
    tests = run_tests(rows, tables)
    write_summary(rows, tables, tests, cvr)
    write_dashboard(rows, tables, tests, cvr)
    for n, e, a, ok in tests:
        print("%s  %-38s expected %-24s actual %s" % ("PASS" if ok else "FAIL", n, e, a))
    print("%d of %d tests pass. Files are in outputs/." % (sum(1 for t in tests if t[3]), len(tests)))
    return 0 if all(t[3] for t in tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
