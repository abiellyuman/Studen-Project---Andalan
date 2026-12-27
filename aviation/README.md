# Arrival review at gate departure

Read Arrival-review.pdf. Confirm the proposed assignments in contributions.txt and the Word report against completed work and regenerate the report. Obtain instructor approval for five members because the brief allows two or three. Check the course AI policy and independently review the findings.

## Reproduce offline with installed dependencies

From this directory, using Python 3.12 and the versions in requirements.txt, run

    python analyze.py
    python report.py

For a fresh environment first run `python -m pip install -r requirements.txt`. Limit OpenMP threads to two on shared machines. No notebook, network or API key is needed for the analysis. Set MPLCONFIGDIR and XDG_CACHE_HOME to writable temporary directories if needed.

## Provenance

US Bureau of Transportation Statistics via [nycflights13](https://github.com/tidyverse/nycflights13/blob/main/R/flights.R) (CC0 package), [BYU CSV mirror](https://raw.githubusercontent.com/byuidatascience/data4python4ds/master/data-raw/flights/flights.csv). The bundled file is the full CSV compressed with GNU gzip. To check the mirror without replacing the snapshot run

    curl -fsSL https://raw.githubusercontent.com/byuidatascience/data4python4ds/master/data-raw/flights/flights.csv -o /tmp/nyc2013.csv
    gzip -dc flights.csv.gz | cmp - /tmp/nyc2013.csv

analyze.py verifies the compressed SHA-256 before reading. Dates are scheduled departure dates. Delays are signed minutes. See page 2 for the analytical data dictionary. Late means arrival delay >= 15 minutes. The review allowance is hypothetical.

## Outputs

- validation.csv contains all threshold candidates. Alerts include equality.
- scores.csv contains counts and metrics for every split and test month. Train rows are in-sample. AP means average precision. Load means fraction flagged.
- predictions.csv.gz contains one row per test flight with model score and binary policy flags. Use date, carrier, flight and origin for inspection. Flight identifiers and actual arrival information are excluded from features.
- daily.csv aggregates test flights, alerts and correct flags (Hits) for the paired day bootstrap. Seed 42 is used throughout.
- Arrival-review.docx is the editable source. Keep the emblem and the two figures in order. Update the text and tables manually if results or contributions change.
- report.py refreshes both figures in a temporary copy and exports Arrival-review.pdf. Install LibreOffice (soffice on PATH) for PDF export. You can also export directly from Word.
