# Arrival review at gate departure

Read Arrival-review.pdf for the technical report, contributions.txt for the role allocation and DATA_DICTIONARY.md for definitions and units. The archive contains both source data and computed results.

## Reproduce offline with installed dependencies

From this directory, using Python 3.12 and the versions in requirements.txt, run

    python analyze.py
    python capacity.py
    python report.py

For a fresh environment first run `python -m pip install -r requirements.txt`. Limit OpenMP threads to two on shared machines. No notebook, network or API key is needed for the analysis. Set MPLCONFIGDIR and XDG_CACHE_HOME to writable temporary directories if needed.

## Provenance

US Bureau of Transportation Statistics via [nycflights13](https://github.com/tidyverse/nycflights13/blob/main/R/flights.R) (CC0 package), [BYU CSV mirror](https://raw.githubusercontent.com/byuidatascience/data4python4ds/master/data-raw/flights/flights.csv). The bundled file is the full CSV compressed with GNU gzip. To check the mirror without replacing the snapshot run

    curl -fsSL https://raw.githubusercontent.com/byuidatascience/data4python4ds/master/data-raw/flights/flights.csv -o /tmp/nyc2013.csv
    gzip -dc flights.csv.gz | cmp - /tmp/nyc2013.csv

analyze.py verifies the compressed SHA-256 before reading. Dates are scheduled departure dates. Delays are signed minutes. See DATA_DICTIONARY.md for all fields. Late means arrival delay >= 15 minutes. The review allowance is hypothetical.

## Outputs

- validation.csv contains all threshold candidates. Alerts include equality.
- scores.csv contains counts and metrics for every split and test month. Train rows are in-sample. AP means average precision. Load means fraction flagged.
- predictions.csv.gz contains one row per test flight with model score and binary policy flags. Use date, carrier, flight and origin for inspection. Flight identifiers and actual arrival information are excluded from features.
- daily.csv aggregates test flights, alerts and correct flags (Hits) for the paired day bootstrap. Seed 42 is used throughout.
- Arrival-review.docx is the editable source. Keep the emblem and the four figures in order. Update the text and tables manually if results or contributions change.
- report.py refreshes all four figures in a temporary copy and exports Arrival-review.pdf. Install LibreOffice (soffice on PATH) for PDF export. Run `python report.py --update-word` to update the figures in the editable document as well.
- Model means histogram gradient boosting (risk). Logistic means L2 logistic regression (logit stores class 1 probability). Standard and Tuned are the 15-minute and validation-selected departure rules. AUC uses the continuous score for each method.
- coefficients.csv gives training means, scales and standardized logistic coefficients. The script prints the intercept. diagnostics.csv gives training Spearman correlations and validation average precision losses from five permutations in fractional units.
- The logistic comparison was added after the original test evaluation. Check it on a new period before operational use.
- capacity.py verifies policy flags and confusion counts and writes capacity.csv for the monthly and quarterly staffing comparisons in Section 6.
