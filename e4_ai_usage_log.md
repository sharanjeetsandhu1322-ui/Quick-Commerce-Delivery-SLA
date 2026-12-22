# E4 — AI Usage Log and Validation

## Sources

The analysis used the supplied raw orders dataset and dark stores dataset. Python, pandas and SQLite were used to clean, analyse and verify the results.

## AI Usage

ChatGPT was used as an AI assistant during the project for:
- Explaining assignment requirements and breaking tasks into steps.
- Drafting and reviewing Python and SQL code.
- Helping debug code and interpret execution errors.
- Preparing analysis summaries and documentation.

## AI Usage Record

| Tool | Task | Prompt Summary | Issue Found | Changes Made |
|---|---|---|---|---|
| ChatGPT | Python cleaning | Help create data-cleaning code | Required verification of duplicate and test-record removal | Checked cleaning counts against dataset |
| ChatGPT | SQL analysis | Calculate SLA and segment performance | Query outputs needed validation | Executed queries in SQLite |
| ChatGPT | Pandas analysis | Calculate category and confidence intervals | Interpretation needed checking | Verified calculations and comparisons |
| ChatGPT | Pipeline development | Build reusable cleaning and summary functions | Checked consistency with earlier analysis | Ran pipeline and compared outputs |
| ChatGPT | Documentation | Draft findings and explain results | Checked wording and unsupported claims | Corrected statements using actual outputs |

## Manual Checks

- Executed Python and SQL code locally.
- Verified raw and cleaned row counts.
- Checked overall, city-wise and weekly SLA calculations.
- Compared SQL and pandas results.
- Checked cluster, category and day-part findings.
- Verified confidence interval calculations and interpretations.
- Reviewed AI-generated claims against available dataset columns and outputs.

## Changes Made

Incorrect figures, unsupported customer satisfaction claims and unsupported rider-shortage explanations were rejected or corrected. The weekly compliance decline was corrected to 5.25 percentage points. The fastest delivery was verified as 2.6 minutes.

## Analysis Limits

AI-generated suggestions were not treated as evidence. All reported findings were checked against the available dataset and local execution outputs. The dataset does not establish the causes of delivery delays.