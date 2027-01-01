"""Additional checks for the first engineering review."""
import numpy as np
import pandas as pd


def tariff_screen(frame, rates=(5, 10, 15), reduction=.05):
    peaks = frame.groupby(frame.interval_start.dt.month).demand_kw.max()
    return pd.DataFrame([{"rate_per_kw_month": r, "baseline_charge": peaks.sum()*r,
                          "gross_difference": peaks.sum()*reduction*r}
                         for r in rates])


def paired_uncertainty(predictions, draws=3000):
    """Resample paired daily losses in circular 7-day blocks with a fixed seed."""
    p = predictions[predictions.block.eq("test")]
    diffs = ((p.actual_kw-p.weekly).abs()-(p.actual_kw-p.boosting).abs()).resample("D").mean()
    rng = np.random.default_rng(42)
    starts = rng.integers(0, len(diffs), size=(draws, (len(diffs)+6)//7))
    ids = ((starts[...,None]+np.arange(7)) % len(diffs)).reshape(draws,-1)[:, :len(diffs)]
    samples = diffs.to_numpy()[ids].mean(axis=1)
    return diffs.mean(), np.quantile(samples,[.025,.975])


def flags(predictions):
    residual = predictions.actual_kw - predictions.boosting
    validation = residual[predictions.block.eq("validation")]
    center = validation.median()
    cutoff = (validation-center).abs().quantile(.99)
    test = predictions[predictions.block.eq("test")].copy()
    test["residual_kw"] = residual.loc[test.index]
    test["deviation_kw"] = (test.residual_kw-center).abs()
    return center, cutoff, test[test.deviation_kw > cutoff].sort_values("deviation_kw", ascending=False)
