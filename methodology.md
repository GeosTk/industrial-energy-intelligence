# Project 01 · Method and follow-up

The [executed notebook](notebooks/01_industrial_energy.ipynb) is the technical report. It contains the equations, examples and checks needed to interpret this snapshot.

| Stage | Implementation | Acceptance check |
|---|---|---|
| Acquisition | Preserve the archive, identify the CSV and record its SHA-256 | Match the supplied file described in the data guide |
| Time axis | Check file order, assign interval ends and subtract 15 minutes for starts | 365 complete days and no unexplained time jumps |
| Engineering | Sum kWh, divide each reading by 0.25 hours to get kW, compute load factors | Daily and interval totals agree. Power times duration matches energy |
| Profile | Compare weekdays, weekends, months and high-demand categories | Check sensitivity to 95th, 99th and 99.5th percentile cutoffs |
| Electrical checks | Compare channel power factors only where one reactive channel is active | Report differences in percentage points and exclude undefined ratios |
| Forecast | Predict 96 intervals at midnight. Use six historical lags, four-week means and calendar features | Modifying the entire forecast day and later readings leaves its features unchanged |
| Evaluation | Persist the prior week, fit ridge and gradient boosting, refit before November | Score interval and daily peak errors separately. Resample paired losses in seven-day blocks |
| Review | Flag large residual deviations from the validation median | Threshold set with September–October only. Review against logs before claiming faults |
| Scenario | Lower each monthly peak by 5% under three illustrative rates | Report gross differences separately from actual costs |

## Decisions to revisit with new information

1. Confirm time semantics, local tariff and settlement interval with meter documentation.
2. Link the highest intervals and the 7 November zero to operational logs.
3. Add production volume and shift schedules with their original availability times.
4. Test on an independent year. Compare forecast errors during ramp-up and shutdown periods.
5. Select a software licence before granting additional reuse rights for the code.
