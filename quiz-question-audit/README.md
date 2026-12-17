# Quiz Question Audit

Find quiz questions that may need a classroom review. The report counts attempts and explicit blanks, calculates the percent correct among attempts, and lists the most-selected wrong answer. It lists all tied wrong answers.

## Run

From this folder, run `py audit.py` on Windows or `python3 audit.py` on macOS or Linux. Use Python 3.10 or later. No packages are required.

## Sample data

Both CSV files are fictional. `answer_key.csv` lists one correct option per question. `answers.csv` uses one row per student and question. A blank answer records a skip. An absent row records no response and does not count as a skip.

In the sample, Q2 has the lowest accuracy among attempted questions, at 25%. Two of four students chose A instead of C. Q3 has one explicit blank and Q4 has no response records. Both show N/A for accuracy.
