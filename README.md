# HR attrition dashboard: the biggest group was not the riskiest

An HR dashboard that shows who leaves a company, measured as a rate instead of a count.

It started in 2023 as an Excel dashboard for my MSc coursework. This is the rebuild: the data, the Excel workbook, a script that reproduces every number, and the tests.

![The dashboard](docs/dashboard.png)

## The question

HR knew how many people had left. It could not say which groups were most likely to leave, so retention effort went to the largest groups by default.

## What the first version got wrong

My first dashboard charted the number of leavers in each group. A count mostly tells you which group is biggest. When I divided leavers by the staff in each group, the answer changed in four of the five views.

| View | Most leavers | Rate of that group | Highest rate |
|---|---|---|---|
| Age band | 25 to 34 (112 leavers) | 20.2% | Under 25: 39.2% (38 of 97) |
| Job role | Team Lead (62 leavers) | 23.9% | Sales Representative: 39.8% (33 of 83) |
| Department | R&D (133 leavers) | 13.8% | Sales: 20.6% (92 of 446) |
| Education | Bachelor's Degree (99 leavers) | 17.3% | High School: 18.2% (31 of 170) |
| Marital status | Single (120 leavers) | 25.5% | Single: 25.5% (120 of 470) |

Two examples of how far a count can mislead:

- R&D had the most leavers, 133 of 237. It also has the lowest attrition rate of the three departments, 13.8%. It is simply the largest department.
- The first marital status chart counted all staff, so married staff came out on top with 673 people. Measured as a rate, single staff leave most often: 25.5%, against 12.5% for married staff.

## What the rebuild found

- 1,470 staff, 237 leavers, an attrition rate of 16.1%.
- Overtime: 30.5% of staff who work overtime left, against 10.4% of staff who do not.
- First year: 34.9% of staff with up to one year at the company left, against 10.4% of staff with ten years or more.
- Pay: 28.6% of staff earning under 3,000 a month left, against 8.9% of staff earning 10,000 or more.
- Travel: 24.9% of frequent travellers left, against 8.0% of staff who do not travel.

**Where to start:** entry-level staff (job level 1) who work overtime. They are 156 people, 10.6% of all staff. 52.6% of them left, and they make up 34.6% of all leavers.

## What I would recommend

1. Review overtime for the 156 entry-level staff first. It is the smallest group that covers a third of the problem.
2. Add check-ins in the first year, where the rate is three times that of long-serving staff.
3. Look at the Sales Representative role on its own. The rate is high, but the group is 83 people, so confirm it with the next data cut before spending on it.
4. Show the rate next to the count on every chart, and mark any group under 50 people as a small group.

## What I would change next

- The data is one snapshot with no dates, so it cannot show a trend or how long people stayed before leaving. I would ask for leaving dates and exit reasons.
- A rate describes a group. It does not prove a cause. Overtime, low pay and junior roles overlap, and a model would be needed to separate them.

## What is in this repo

| Path | What it is |
|---|---|
| `data/hr-sample.csv` | 1,470 staff records, 29 columns. Made-up people. |
| `data/README.md` | Column list, source and licence |
| `analysis/attrition.py` | Builds every table, the summary and the HTML dashboard. Runs 9 tests. |
| `analysis/build_workbook.py` | Builds the Excel workbook |
| `dashboard/hr-attrition-dashboard.xlsx` | The dashboard in Excel. Every number is a formula on the Data sheet. |
| `outputs/` | One CSV per view, `count-vs-rate.csv`, `focus-group.csv`, `summary.md`, `dashboard.html` |
| `docs/kpi-definitions.md` | How each measure is calculated |
| `docs/user-stories.md` | Who the dashboard is for and the acceptance criteria |

## Run it

```
python analysis/attrition.py
```

It needs Python 3.8 or later and nothing else. It prints the 9 tests and writes the files in `outputs/`.

The Excel workbook needs one package:

```
pip install openpyxl
python analysis/build_workbook.py
```

## The data

The data is the IBM HR Analytics Employee Attrition and Performance sample, a fictional data set created by IBM data scientists and shared on Kaggle. Nobody in it is a real person, and it is not the data of any real employer. Details and licence are in `data/README.md`.

## Background

MSc Business Analytics coursework, University of Exeter Business School, 2023. The case was a UK retailer. The dashboard covered employee demographics, attrition and job satisfaction. Rebuilt in 2026.
