# User stories

## Who uses the dashboard

| User | What they need from it |
|---|---|
| HR business partner | Which groups to speak to first |
| Head of HR | One attrition figure they can defend, and where it comes from |
| Department manager | How their own area compares with the rest |

## Stories and acceptance criteria

### US-01 Overall attrition

As a Head of HR, I want one attrition rate for the company, so that I can report the same figure every time.

- The rate is leavers divided by staff.
- Staff, leavers and current staff are shown next to it.
- The figure matches the data: 237 of 1,470, or 16.1%.

### US-02 Attrition by group, as a rate

As an HR business partner, I want the attrition rate for each group, so that I can see where people are most likely to leave.

- Each view shows the rate, the leavers and the staff in the group.
- Groups are listed from the highest rate to the lowest.
- The views are age band, job role, department, marital status, education, overtime, years at company and monthly income.

### US-03 Count against rate

As a Head of HR, I want to see when the largest group and the riskiest group are different, so that I do not fund the wrong one.

- For each view, the table shows the group with the most leavers and the group with the highest rate.
- The table says Yes or No on whether they are the same group.

### US-04 Where to start

As an HR business partner, I want one group to start with, so that the first action covers as much of the problem as possible.

- The group is described by rules a manager can check: job level 1 and works overtime.
- Its size, rate and share of all leavers are shown.

### US-05 Small groups

As a department manager, I want small groups marked, so that I do not react to a rate built on a handful of people.

- Any group under 50 staff is marked as a small group in the summary.

### US-06 Numbers I can trace

As a Head of HR, I want every figure to trace back to the data, so that the dashboard survives a challenge.

- Every number in the Excel workbook is a formula on the Data sheet.
- The script runs 9 tests and prints the expected and the actual value for each.

## Tests

| Test | Checks | Expected |
|---|---|---|
| T1 | One row per employee | 1,470 rows, 1,470 ids |
| T2 | Leavers and overall rate | 237 leavers, 16.1% |
| T3 | Every view adds up to all staff | 10 of 10 |
| T4 | Every view adds up to all leavers | 10 of 10 |
| T5 | No group without a label | 0 blank |
| T6 | Age band with the most leavers | 25 to 34 (112 leavers) |
| T7 | Age band with the highest rate | Under 25 (39.2%) |
| T8 | Average job satisfaction | 2.63 of 4 |
| T9 | Focus group size and rate | 156 staff, 82 leavers, 52.6% |

Run `python analysis/attrition.py` to see the result of each.
