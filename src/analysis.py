"""Validate the source year before constructing a quarter-hour time axis."""
import numpy as np
import pandas as pd

E = "Usage_kWh"
QR = ["Lagging_Current_Reactive.Power_kVarh", "Leading_Current_Reactive_Power_kVarh"]
PF = ["Lagging_Current_Power_Factor", "Leading_Current_Power_Factor"]
NUM = [E, *QR, *PF, "CO2(tCO2)", "NSM"]
FIELDS = set(NUM + ["date", "WeekStatus", "Day_of_week", "Load_Type"])
STEP = pd.Timedelta(minutes=15)


def audit(raw):
    if set(raw.columns) != FIELDS or len(raw.columns) != len(FIELDS):
        raise ValueError(f"Unexpected schema. Missing {FIELDS-set(raw.columns)}, extra {set(raw.columns)-FIELDS}")
    t = pd.to_datetime(raw.date, format="%d/%m/%Y %H:%M", errors="coerce")
    values = raw[NUM].apply(pd.to_numeric, errors="coerce")
    midnight = t.dt.hour.eq(0) & t.dt.minute.eq(0)
    # The source records midnight LAST under the preceding production date.
    rollover = midnight & t.shift().eq(t + pd.Timedelta(hours=23, minutes=45))
    end = t + pd.to_timedelta(rollover.astype(int), unit="D")
    start = end - STEP
    days = t.dt.normalize().value_counts()
    weekday = np.where(t.dt.weekday < 5, "Weekday", "Weekend")
    problems = {
        "missing_cells": raw.isna().sum().sum(),
        "duplicate_rows": raw.duplicated().sum(),
        "duplicate_timestamps": t.duplicated().sum(),
        "invalid_timestamps": t.isna().sum(),
        "nonfinite_numeric": (~np.isfinite(values)).sum().sum(),
        "negative_energy": (values[[E, *QR]] < 0).sum().sum(),
        "invalid_power_factor": ((values[PF] < 0) | (values[PF] > 100)).sum().sum(),
        "clock_mismatches": values.NSM.ne(t.dt.hour * 3600 + t.dt.minute * 60).sum(),
        "day_name_mismatches": raw.Day_of_week.ne(t.dt.day_name()).sum(),
        "day_type_mismatches": raw.WeekStatus.ne(weekday).sum(),
        "unknown_load": (~raw.Load_Type.isin(["Light_Load", "Medium_Load", "Maximum_Load"])).sum(),
        "ambiguous_midnights": (midnight & ~rollover).sum(),
        "off_grid_minutes": (t.dt.minute % 15 != 0).sum(),
        "irregular_steps": end.diff().iloc[1:].ne(STEP).sum(),
        "incomplete_days": days.ne(96).sum(),
        "wrong_coverage": int(len(raw) != 35040 or len(days) != 365 or
                              start.iloc[0] != pd.Timestamp("2018-01-01") or
                              end.iloc[-1] != pd.Timestamp("2019-01-01")),
    }
    info = dict(rows=len(raw), columns=len(raw.columns), days=len(days),
                midnight_adjustments=int(rollover.sum()), zeros=int(values[E].eq(0).sum()),
                checks={name: int(n) for name, n in problems.items()})
    if any(problems.values()):
        return info, None
    frame = raw.copy()
    frame[NUM] = values
    frame["interval_end"] = end
    frame["interval_start"] = start
    frame["demand_kw"] = values[E] / 0.25
    frame["day"] = start.dt.normalize()
    frame["hour"] = start.dt.hour
    return info, frame


def summarize(df):
    daily = df.groupby("day").agg(energy_kwh=(E, "sum"), peak_kw=("demand_kw", "max"),
                                  average_kw=("demand_kw", "mean"), day_type=("WeekStatus", "first"))
    daily["load_factor"] = daily.average_kw / daily.peak_kw.replace(0, np.nan)
    peak = df.loc[df.demand_kw.idxmax()]
    high = df[df.demand_kw >= df.demand_kw.quantile(.99)]
    metrics = {
        "energy_kwh": round(float(df[E].sum()), 2),
        "average_kw": float(df.demand_kw.mean()), "peak_kw": float(peak.demand_kw),
        "peak_start": str(peak.interval_start), "peak_end": str(peak.interval_end),
        "peak_label": peak.Load_Type, "load_factor": float(df.demand_kw.mean() / peak.demand_kw),
        "p99_kw": float(df.demand_kw.quantile(.99)), "high_intervals": len(high),
        "weekday_high": int(high.WeekStatus.eq("Weekday").sum()),
        "high_by_label": high.Load_Type.value_counts().to_dict(),
        "mean_daily_kwh": daily.groupby("day_type").energy_kwh.mean().to_dict(),
        "reactive_kvarh": df[QR].sum().round(2).to_dict(),
        "median_pf_percent": df[PF].median().to_dict(),
    }
    return daily, metrics
