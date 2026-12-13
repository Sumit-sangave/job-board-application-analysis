============================================================
             JOB BOARD APPLICATION ANALYSIS
                 July - September 2026
============================================================

1. PROJECT OVERVIEW
------------------------------------------------------------

This project analyses student job applications to evaluate
recruitment source performance, application completion and
employer response times.

The analysis was performed using Python, Pandas and Matplotlib.


2. DATASET OVERVIEW
------------------------------------------------------------

Dataset              : job-board-applications.csv
Original records     : 1,206
Duplicate records    : 6
Final applications   : 1,200
Total columns        : 11
Analysis period      : July - September 2026


3. HOW TO RUN THE ANALYSIS
------------------------------------------------------------

OPTION A - Python Terminal

Requirements:
- Python 3.11 or 3.12
- Pandas
- Matplotlib

Step 1: Extract the ZIP file.

Step 2: Open the terminal in the extracted folder.

Step 3: Install the required libraries.

python -m pip install pandas==2.2.3 matplotlib==3.10.8

Step 4: Execute the Python script.

python analysis.py


4. DATA CLEANING AND VALIDATION
------------------------------------------------------------

- Removed six exact duplicate records.

- Verified 1,200 unique application IDs.

- Standardised nine inconsistent work mode entries.

- Converted application dates into datetime format.

- Verified that all application dates fall within the
  specified analysis period.

- Replaced 15 missing recruitment sources with "unknown".

- Excluded unknown sources from recruitment rankings while
  retaining them for the remaining analysis.

- Retained 234 missing values in days_to_first_reply because
  they represent applications without a recorded response.

- Excluded missing reply values from mean and median response
  time calculations while including them in the calculation
  of pending response percentages.

- Validated application steps, stipend amounts, recruitment
  stages and response time values.


5. ANALYTICAL METHODOLOGY
------------------------------------------------------------

Question 1 - Recruitment Source Performance

Hires per 100 applications =
(Total hires / Total applications) x 100


Question 2 - Application Completion Analysis

Shortlisting rate =
(Shortlisted applications / Total applications) x 100

Completed applications   : 4 steps
Incomplete applications  : 0 to 3 steps


Question 3 - Employer Response Analysis

Paid roles   : Monthly stipend greater than zero
Unpaid roles : Monthly stipend equal to zero

No reply percentage =
(Applications without reply / Total applications) x 100

Mean and median response times were calculated using
applications with recorded replies.

All differences were calculated using unrounded values.


6. OUTPUT FILES
------------------------------------------------------------

sources.csv       - Overall recruitment source analysis
roles.csv         - Role-wise recruitment source analysis
steps.csv         - Application completion analysis
replies.csv       - Employer response time analysis
chart.png         - Hiring rate by recruitment source
Manager-note.txt  - Findings and business recommendation


7. DATA LIMITATIONS
------------------------------------------------------------

- Small sample sizes may affect recruitment source rankings.

- Missing recruitment sources limit source attribution.

- Missing response times indicate pending replies.
  Permanent non-response cannot be established.

- Application completion and shortlisting demonstrate an
  association. Causation cannot be established from the
  available data.

- The dataset represents applications and does not provide
  unique applicant identifiers.


8. AI TOOL DISCLOSURE
------------------------------------------------------------

OpenAI ChatGPT was used to assist with Python coding,
data cleaning, output formatting and documentation.

I executed the Python script locally, reviewed the results
and identified areas for improvement, particularly terminal
output formatting and the handling of missing values.

ChatGPT also assisted in implementing these improvements
and refining the analytical presentation.