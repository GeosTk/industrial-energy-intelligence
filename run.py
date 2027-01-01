"""Run the project from a local input or from the UCI source."""
import argparse
import json
from pathlib import Path
from urllib.error import URLError
from zipfile import BadZipFile

from src.acquire import load, ROOT
from src.analysis import audit, summarize, E, PF
from src.forecast import evaluate
from src.dashboard import build_dashboard
from src.diagnostics import tariff_screen, paired_uncertainty, flags
from src.plots import profile, forecast_plot


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Source CSV or ZIP")
    args = parser.parse_args()
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    try:
        raw, provenance = load(args.input)
    except (OSError, URLError, BadZipFile, ValueError) as exc:
        raise SystemExit(f"{exc}. Supply the UCI archive with python run.py --input PATH") from exc
    checks, df = audit(raw)
    write_json(out/"audit.json", {**provenance, **checks})
    if df is None:
        raise SystemExit("Audit failed. See outputs/audit.json. Disregard any previous results.")
    daily, metrics = summarize(df)
    scores, pred = evaluate(df)
    build_dashboard(df, pred, out)
    center, threshold, alerts = flags(pred)
    gain, bounds = paired_uncertainty(pred)
    metrics.update(mae_gain_kw=gain, bootstrap_95_kw=bounds.tolist(), residual_center_kw=center,
                   residual_cutoff_kw=threshold, review_count=len(alerts))
    alerts.to_csv(out/"review.csv", float_format="%.4f")
    tariff_screen(df).to_csv(out/"tariff.csv",index=False,float_format="%.2f")
    write_json(out/"metrics.json", metrics)
    daily.to_csv(out/"daily.csv",float_format="%.4f")
    scores.to_csv(out/"scores.csv", index=False, float_format="%.4f")
    pred.to_csv(out/"forecasts.csv", float_format="%.4f")
    df.nlargest(20,"demand_kw")[["interval_start","interval_end",E,"demand_kw",
                                   "Load_Type",*PF]].to_csv(out/"top20.csv", index=False)
    profile(df).savefig(out/"profile.png",dpi=155)
    forecast_plot(pred).savefig(out/"peak.png",dpi=155)
    print(f"{len(df):,} readings | {metrics['energy_kwh']:,.2f} kWh | {metrics['peak_kw']:.2f} kW peak")
    print(scores.round(2).to_string(index=False))
    print("Results saved under",out)


if __name__ == "__main__":
    main()
