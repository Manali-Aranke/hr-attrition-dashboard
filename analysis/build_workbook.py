"""Builds dashboard/hr-attrition-dashboard.xlsx from data/hr-sample.csv.

Run from the repo folder:  python analysis/build_workbook.py
Needs openpyxl:            pip install openpyxl

Every number on the Dashboard sheet is an Excel formula on the Data sheet,
so a change to the data changes the dashboard.
"""
import csv
import io
import os

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "hr-sample.csv")
OUT = os.path.join(ROOT, "dashboard", "hr-attrition-dashboard.xlsx")

TEXT_COLUMNS = {"gender", "marital_status", "education", "education_field", "department",
                "job_role", "overtime", "business_travel", "attrition"}
# helper columns added to the Data sheet as formulas: name -> formula for row {r}
BANDS = [
    ("age_band", "age",
     '=IF({c}{r}<25,"Under 25",IF({c}{r}<35,"25 to 34",IF({c}{r}<45,"35 to 44",IF({c}{r}<55,"45 to 54","55 and over"))))'),
    ("tenure_band", "years_at_company",
     '=IF({c}{r}<=1,"0 to 1 year",IF({c}{r}<=4,"2 to 4 years",IF({c}{r}<=9,"5 to 9 years","10 years or more")))'),
    ("income_band", "monthly_income",
     '=IF({c}{r}<3000,"Under 3,000",IF({c}{r}<6000,"3,000 to 5,999",IF({c}{r}<10000,"6,000 to 9,999","10,000 or more")))'),
]
# (heading, Data column, groups in the order shown; None = order by rate, highest first)
VIEWS = [
    ("Age band", "age_band", ["Under 25", "25 to 34", "35 to 44", "45 to 54", "55 and over"]),
    ("Job role", "job_role", None),
    ("Department", "department", None),
    ("Marital status", "marital_status", ["Single", "Married", "Divorced"]),
    ("Education", "education", ["High School", "Associate's Degree", "Bachelor's Degree", "Master's Degree", "Doctoral Degree"]),
    ("Works overtime", "overtime", ["Yes", "No"]),
    ("Years at company", "tenure_band", ["0 to 1 year", "2 to 4 years", "5 to 9 years", "10 years or more"]),
    ("Monthly income", "income_band", ["Under 3,000", "3,000 to 5,999", "6,000 to 9,999", "10,000 or more"]),
]
COMPARE = ["Age band", "Job role", "Department", "Marital status", "Education"]
CHARTS = ["Age band", "Job role", "Department", "Years at company"]

GREEN = PatternFill("solid", fgColor="185844")
PALE = PatternFill("solid", fgColor="E6E9DF")
WHITE_BOLD = Font(bold=True, color="FFFFFF")
BOLD = Font(bold=True)
PCT = "0.0%"


def groups_by_rate(rows, column):
    staff, leavers = {}, {}
    for r in rows:
        g = r[column]
        staff[g] = staff.get(g, 0) + 1
        leavers[g] = leavers.get(g, 0) + (1 if r["attrition"] == "Yes" else 0)
    return sorted(staff, key=lambda g: (-leavers[g] / staff[g], g))


def header(ws, row, labels):
    for i, label in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=label)
        c.fill, c.font = GREEN, WHITE_BOLD
        c.alignment = Alignment(horizontal="left" if i == 1 else "right", vertical="center")


def main():
    with io.open(DATA, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    names = list(rows[0].keys())
    n = len(rows)
    last = n + 1

    wb = Workbook()
    wb.properties.creator = "Manali Aranke"
    wb.properties.title = "HR attrition dashboard"
    dash = wb.active
    dash.title = "Dashboard"
    data = wb.create_sheet("Data")

    # ---- Data sheet
    col = {}
    for i, name in enumerate(names, start=1):
        col[name] = get_column_letter(i)
        c = data.cell(row=1, column=i, value=name)
        c.fill, c.font = GREEN, WHITE_BOLD
    for ri, r in enumerate(rows, start=2):
        for i, name in enumerate(names, start=1):
            v = r[name]
            data.cell(row=ri, column=i, value=v if name in TEXT_COLUMNS else int(v))
    for k, (name, source, formula) in enumerate(BANDS):
        ci = len(names) + 1 + k
        col[name] = get_column_letter(ci)
        c = data.cell(row=1, column=ci, value=name)
        c.fill, c.font = GREEN, WHITE_BOLD
        for ri in range(2, last + 1):
            data.cell(row=ri, column=ci, value=formula.format(c=col[source], r=ri))
    data.freeze_panes = "B2"
    for i in range(1, len(names) + len(BANDS) + 1):
        data.column_dimensions[get_column_letter(i)].width = 18

    def rng(name):
        return "Data!$%s$2:$%s$%d" % (col[name], col[name], last)

    left = rng("attrition")

    # ---- Dashboard sheet: work out where each table goes first
    first_table_row = 20
    place = {}
    row = first_table_row
    for head, column, order in VIEWS:
        groups = order or groups_by_rate(rows, column)
        place[head] = (row, column, groups)
        row += len(groups) + 3

    dash["A1"] = "HR attrition dashboard"
    dash["A1"].font = Font(bold=True, size=18, color="102F27")
    dash["A2"] = "Who leaves, measured as a rate. IBM's public HR sample: made-up people. Every number is a formula on the Data sheet."
    dash["A2"].font = Font(color="44584F")

    kpis = [
        ("Staff", "=COUNTA(%s)" % rng("employee_id"), "#,##0"),
        ("Leavers", '=COUNTIF(%s,"Yes")' % left, "#,##0"),
        ("Current staff", "=A5-B5", "#,##0"),
        ("Attrition rate", "=B5/A5", PCT),
        ("Job satisfaction, of 4", "=AVERAGE(%s)" % rng("job_satisfaction"), "0.00"),
        ("Average age", "=AVERAGE(%s)" % rng("age"), "0"),
    ]
    for i, (label, formula, fmt) in enumerate(kpis, start=1):
        c = dash.cell(row=4, column=i, value=label)
        c.fill, c.font = GREEN, WHITE_BOLD
        v = dash.cell(row=5, column=i, value=formula)
        v.font, v.number_format, v.fill = Font(bold=True, size=16), fmt, PALE
        v.alignment = Alignment(horizontal="left")

    # count against rate
    dash["A7"] = "The largest group tops a count. The rate shows where the risk is."
    dash["A7"].font = Font(bold=True, size=13)
    header(dash, 8, ["View", "Most leavers", "Leavers", "Rate of that group", "Highest rate", "Rate", "Same group"])
    for i, head in enumerate(COMPARE):
        r = 9 + i
        top, _, groups = place[head]
        a, b = top + 2, top + 1 + len(groups)
        g, lv, rt = "$A$%d:$A$%d" % (a, b), "$C$%d:$C$%d" % (a, b), "$D$%d:$D$%d" % (a, b)
        dash.cell(row=r, column=1, value=head)
        dash.cell(row=r, column=2, value="=INDEX(%s,MATCH(MAX(%s),%s,0))" % (g, lv, lv))
        dash.cell(row=r, column=3, value="=MAX(%s)" % lv)
        dash.cell(row=r, column=4, value="=INDEX(%s,MATCH(MAX(%s),%s,0))" % (rt, lv, lv)).number_format = PCT
        dash.cell(row=r, column=5, value="=INDEX(%s,MATCH(MAX(%s),%s,0))" % (g, rt, rt))
        dash.cell(row=r, column=6, value="=MAX(%s)" % rt).number_format = PCT
        same = dash.cell(row=r, column=7, value='=IF(B%d=E%d,"Yes","No")' % (r, r))
        same.font = BOLD
        same.alignment = Alignment(horizontal="right")

    # where to start
    dash["A15"] = "Where to start"
    dash["A15"].font = Font(bold=True, size=13)
    header(dash, 16, ["Group", "Staff", "Share of staff", "Leavers", "Rate", "Share of leavers"])
    both = '%s,1,%s,"Yes"' % (rng("job_level"), rng("overtime"))
    dash["A17"] = "Job level 1 and works overtime"
    dash["B17"] = "=COUNTIFS(%s)" % both
    dash["C17"] = "=B17/$A$5"
    dash["D17"] = '=COUNTIFS(%s,%s,"Yes")' % (both, left)
    dash["E17"] = "=D17/B17"
    dash["F17"] = "=D17/$B$5"
    for cell in ("C17", "E17", "F17"):
        dash[cell].number_format = PCT
    for cell in ("A17", "B17", "C17", "D17", "E17", "F17"):
        dash[cell].font = BOLD

    # one table per view
    for head, _, _ in VIEWS:
        top, column, groups = place[head]
        dash.cell(row=top, column=1, value=head).font = Font(bold=True, size=13)
        header(dash, top + 1, ["Group", "Staff", "Leavers", "Rate", "Share of leavers"])
        for k, g in enumerate(groups):
            r = top + 2 + k
            dash.cell(row=r, column=1, value=g)
            dash.cell(row=r, column=2, value="=COUNTIF(%s,$A%d)" % (rng(column), r))
            dash.cell(row=r, column=3, value='=COUNTIFS(%s,$A%d,%s,"Yes")' % (rng(column), r, left))
            dash.cell(row=r, column=4, value="=C%d/B%d" % (r, r)).number_format = PCT
            dash.cell(row=r, column=5, value="=C%d/$B$5" % r).number_format = PCT

    # charts: attrition rate by group
    anchor_row = 4
    for head in CHARTS:
        top, _, groups = place[head]
        chart = BarChart()
        chart.type = "bar"
        chart.title = "Attrition rate by %s" % head.lower()
        chart.title.overlay = False
        chart.legend = None
        chart.y_axis.numFmt = "0%"
        chart.y_axis.majorGridlines = None
        chart.y_axis.delete = False
        chart.x_axis.delete = False
        chart.x_axis.scaling.orientation = "maxMin"  # first group at the top
        chart.y_axis.crosses = "max"  # keeps the percent axis at the bottom
        vals = Reference(dash, min_col=4, min_row=top + 2, max_row=top + 1 + len(groups))
        cats = Reference(dash, min_col=1, min_row=top + 2, max_row=top + 1 + len(groups))
        chart.add_data(vals, titles_from_data=False)
        chart.set_categories(cats)
        chart.series[0].graphicalProperties.solidFill = "185844"
        chart.height, chart.width = 7.0, 15.0
        dash.add_chart(chart, "I%d" % anchor_row)
        anchor_row += 15

    for letter, width in zip("ABCDEFG", (30, 24, 16, 20, 24, 16, 14)):
        dash.column_dimensions[letter].width = width
    dash.sheet_view.showGridLines = False
    dash.freeze_panes = "A4"
    wb.calculation.fullCalcOnLoad = True

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("wrote", os.path.relpath(OUT, ROOT), "| %d rows on the Data sheet" % n)


if __name__ == "__main__":
    main()
