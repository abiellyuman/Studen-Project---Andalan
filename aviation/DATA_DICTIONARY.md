# AE5004 Group 3 data dictionary

## flights.csv.gz

One record per scheduled NYC departure in 2013 (336,776 rows). Source and integrity check appear in README.md. Read gzip CSVs with pandas.read_csv or extract them with 7-Zip. NA denotes a missing observation. Exclude missing departure or arrival delays from model development and evaluation. Do not replace them with zero.

| Field | Definition | Unit or encoding |
|---|---|---|
| year, month, day | Scheduled departure date components | Local calendar year, month 1–12, day 1–31 |
| dep_time, sched_dep_time | Actual and scheduled departure | Local HHMM, leading zeros omitted, 2400 represents midnight |
| arr_time, sched_arr_time | Actual and scheduled arrival | Destination local HHMM, same convention |
| dep_delay | Actual minus scheduled gate departure | Minutes, negative means early |
| arr_delay | Actual minus scheduled gate arrival | Minutes, negative means early |
| carrier | Airline | Two-character carrier code |
| flight | Airline flight number | Identifier, not unique |
| tailnum | Aircraft registration | Identifier |
| origin, dest | Departure and destination airports | Three-letter airport codes |
| air_time | Airborne duration | Minutes |
| distance | Airport pair distance | Statute miles |
| hour, minute | Scheduled departure clock components | Local hour 0–23, minute 0–59 |
| time_hour | Scheduled departure hour as timestamp | ISO 8601 UTC, rounded down to hour |

## predictions.csv.gz and daily.csv

Predictions contain 82,609 complete test flights. Repeated source fields retain their definitions. Daily counts use scheduled departure dates.

| Field | Meaning and units |
|---|---|
| date, weekday | Local scheduled departure date YYYY-MM-DD and day number Monday 0 to Sunday 6 |
| late | 1 when arrival delay reaches 15 minutes, 0 otherwise. Daily file counts late flights |
| risk, logit | Boosting and logistic estimates of class 1 probability, 0–1 |
| Standard, Tuned, Model, Logistic | Flag for departure delay ≥15 min, delay ≥13 min, boosting ≥0.29 or logistic ≥0.29 respectively. 1 means review. Daily file sums available flags |
| ModelHits, TunedHits, LogisticHits | Correct positive alerts per day, flights |
| n | Flights in the day or evaluation subset |

## Other CSV outputs

- scores and validation — period identifies the split or month. rule identifies the policy above. score names the predictor. threshold is inclusive, in minutes for dep_delay and probability units otherwise. tn, fp, fn, tp count correct negatives, false alarms, missed late arrivals and correct alerts. load is alerts/n. precision is tp/(tp+fp), recall is tp/(tp+fn), f1 is their harmonic mean. auc is ROC area and ap is average precision. All are fractions from 0 to 1.
- coefficients — the first column identifies the predictor. origin_EWR, origin_JFK and origin_LGA are 0/1 indicators. mean and scale are training mean and population standard deviation in input units. coefficient is the fitted log odds change per standard deviation, with other inputs fixed.
- diagnostics — feature identifies the input. rho is the training rank correlation with late (undefined for nominal airport). mean_ap_drop and sd are the mean and sample standard deviation of five validation average precision losses, in fractional units.
- capacity — period and rule as above. checks counts flagged flights. allowance is the integer review budget at 20%. excess counts checks above that budget, with a minimum of zero. days_over counts days above 20%. feasible is true if total checks fit the period allowance. extra_checks and extra_hits are changes in checks and correctly identified late flights relative to Standard, in flights.
