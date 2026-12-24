# Data

`hr-sample.csv` has one row per employee: 1,470 rows and 29 columns.

## Source

IBM HR Analytics Employee Attrition and Performance, a fictional data set created by IBM data scientists.
Listing: https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset

The people in it are made up. It is not the data of any real employer.

## Licence

The Kaggle listing states: Database: Open Database, Contents: Database Contents. That is the Open Database License (ODbL) 1.0 for the database and the Database Contents License (DbCL) 1.0 for its contents. This adapted copy is shared under the same terms.

- ODbL: https://opendatacommons.org/licenses/odbl/1-0/
- DbCL: https://opendatacommons.org/licenses/dbcl/1-0/

## What was changed from the source

- Columns that hold one value for every row were dropped (over 18, standard hours, employee count), and so were the daily, hourly and monthly rate columns, which the dashboard does not use.
- Education is written as a label instead of a number from 1 to 5: High School, Associate's Degree, Bachelor's Degree, Master's Degree, Doctoral Degree.
- Department names are shortened to Sales, R&D and HR.
- Five job titles follow the coursework workbook, which relabelled them for a retail case: Research Scientist is Data Scientist, Laboratory Technician is Team Lead, Healthcare Representative is Operations Analyst, Manager is Store Manager, and Research Director is Customer Service Specialist. The counts are unchanged.
- Business travel is written as None, Rarely or Frequently.

## Columns

| Column | Meaning |
|---|---|
| `employee_id` | Employee number from the source |
| `age` | Age in years |
| `gender` | Female or Male |
| `marital_status` | Single, Married or Divorced |
| `education` | Highest level of education |
| `education_field` | Field of study |
| `department` | Sales, R&D or HR |
| `job_role` | Job title |
| `job_level` | 1 (entry) to 5 (senior) |
| `monthly_income` | Monthly pay, no currency given in the source |
| `overtime` | Yes or No |
| `business_travel` | None, Rarely or Frequently |
| `distance_from_home` | Distance to work |
| `years_at_company` | Years with this employer |
| `years_in_current_role` | Years in the current role |
| `years_since_last_promotion` | Years since the last promotion |
| `years_with_current_manager` | Years with the current manager |
| `total_working_years` | Years of work in total |
| `num_companies_worked` | Number of earlier employers |
| `training_times_last_year` | Training sessions last year |
| `percent_salary_hike` | Last pay rise, in percent |
| `stock_option_level` | 0 to 3 |
| `job_satisfaction` | 1 (low) to 4 (very high) |
| `environment_satisfaction` | 1 (low) to 4 (very high) |
| `relationship_satisfaction` | 1 (low) to 4 (very high) |
| `work_life_balance` | 1 (bad) to 4 (best) |
| `job_involvement` | 1 (low) to 4 (very high) |
| `performance_rating` | 3 or 4 in this data |
| `attrition` | Yes if the employee left, otherwise No |
