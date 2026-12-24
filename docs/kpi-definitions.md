# KPI definitions

Every number on the dashboard comes from one of these rules. The script and the Excel workbook use the same rules.

| Measure | Rule | Value in this data |
|---|---|---|
| Staff | Count of rows. One row is one employee. | 1,470 |
| Leavers | Count of rows where `attrition` is Yes | 237 |
| Current staff | Staff minus leavers | 1,233 |
| Attrition rate | Leavers divided by staff | 16.1% |
| Attrition rate of a group | Leavers in the group divided by staff in the group | For example, Under 25: 38 of 97 = 39.2% |
| Share of leavers | Leavers in the group divided by all leavers | For example, R&D: 133 of 237 = 56.1% |
| Average job satisfaction | Mean of `job_satisfaction`, on a scale of 1 to 4 | 2.63 |
| Average age | Mean of `age` | 37 |

## Rate and share are different questions

- The **rate** answers: how likely is someone in this group to leave? Use it to decide where the risk is.
- The **share** answers: how much of the total does this group explain? Use it to decide how much a fix could move the overall number.

A good target is high on both. That is why the dashboard picks entry-level staff who work overtime: a rate of 52.6% and a share of 34.6%.

## Bands

| Band | Rule |
|---|---|
| Age | Under 25, 25 to 34, 35 to 44, 45 to 54, 55 and over |
| Years at company | 0 to 1 year, 2 to 4 years, 5 to 9 years, 10 years or more |
| Monthly income | Under 3,000, 3,000 to 5,999, 6,000 to 9,999, 10,000 or more |

## Small groups

A group with fewer than 50 staff is marked as a small group. One or two leavers move its rate by several points, so read it with care. In this data the only one is Doctoral Degree, with 48 staff.
