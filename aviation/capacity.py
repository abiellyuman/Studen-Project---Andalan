"""Reproduce the staffing decision using only predictions and evaluation outputs."""
import pandas as pd

p = pd.read_csv("predictions.csv.gz", parse_dates=["date"])
scores = pd.read_csv("scores.csv").set_index(["period", "rule"])
assert len(p) == 82609 and p.date.nunique() == 92
assert p.late.eq(p.arr_delay.ge(15)).all()
rows = []
for period, month in [('Test', None), ('Oct', 10), ('Nov', 11), ('Dec', 12)]:
    flights = p if month is None else p[p.date.dt.month == month]
    allowance = len(flights) // 5
    for rule, field in [('Standard','dep_delay'), ('Tuned','dep_delay'),
                        ('Model','risk'), ('Logistic','logit')]:
        metrics = scores.loc[(period, rule)]
        flags = flights[rule]
        assert flags.eq(flights[field].ge(metrics.threshold)).all()
        checks = int(flags.sum())
        hits = int(flags.dot(flights.late))
        assert hits == metrics.tp and checks == metrics.tp + metrics.fp
        assert len(flights) == metrics.n and flights.late.sum() == hits + metrics.fn
        days_over = int((flags.groupby(flights.date).mean() > 0.2).sum())
        delta = flags - flights.Standard
        rows.append(dict(period=period, rule=rule, checks=checks, allowance=allowance,
                         excess=max(0, checks-allowance), days_over=days_over,
                         feasible=checks <= allowance, extra_checks=int(delta.sum()),
                         extra_hits=int(delta.dot(flights.late))))
result = pd.DataFrame(rows)
result.to_csv('capacity.csv', index=False)
quarter = result[result.period == 'Test']
print(result.to_string(index=False))
print('Policies within quarterly budget:', quarter.loc[quarter.feasible, 'rule'].tolist())
