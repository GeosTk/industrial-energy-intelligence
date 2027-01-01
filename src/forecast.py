"""Forecast the next 96 quarter-hours at midnight with a fixed model per evaluation block."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


def features(kw):
    idx = kw.index
    slot = idx.hour * 4 + idx.minute // 15
    x = pd.DataFrame(index=idx)
    for d in [1, 2, 7, 14, 21, 28]:
        x[f"lag_{d}d"] = kw.shift(96 * d)
    x["prior_four_weeks"] = x[["lag_7d", "lag_14d", "lag_21d", "lag_28d"]].mean(axis=1)
    x["slot"] = slot
    x["dow"] = idx.dayofweek
    x["weekend"] = (idx.dayofweek >= 5).astype(int)
    x["sin"] = np.sin(2*np.pi*slot/96)
    x["cos"] = np.cos(2*np.pi*slot/96)
    return x.dropna()


def evaluate(df):
    kw = df.set_index("interval_start").demand_kw
    x = features(kw)
    results, predictions = [], []
    for block, cutoff, stop in [("validation", "2018-09-01", "2018-11-01"),
                                ("test", "2018-11-01", "2019-01-01")]:
        train = x[x.index < cutoff]
        future = x[(x.index >= cutoff) & (x.index < stop)]
        actual = kw.loc[future.index]
        out = pd.DataFrame(dict(actual_kw=actual, weekly=future.lag_7d, block=block))
        models = {
            "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10)),
            "boosting": HistGradientBoostingRegressor(max_iter=110, max_leaf_nodes=15,
                         learning_rate=.07, early_stopping=False, random_state=42)
        }
        with threadpool_limits(limits=2):
            for name, model in models.items():
                model.fit(train, kw.loc[train.index])
                out[name] = np.maximum(0, model.predict(future))
        for name in ["weekly", *models]:
            err = out[name] - actual
            peak_err = out[name].resample("D").max() - actual.resample("D").max()
            results.append(dict(block=block, model=name, n=len(out),
                                MAE_kW=err.abs().mean(), RMSE_kW=np.sqrt((err**2).mean()),
                                WAPE_pct=100*err.abs().sum()/actual.abs().sum(),
                                daily_peak_MAE_kW=peak_err.abs().mean()))
        predictions.append(out)
    return pd.DataFrame(results), pd.concat(predictions)
