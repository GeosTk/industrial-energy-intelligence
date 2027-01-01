import json
from .acquire import ROOT


def build_dashboard(frame, predictions, out):
    days = {str(day.date()): {"actual": values.demand_kw.round(2).tolist()}
            for day, values in frame.groupby("day")}
    for day, group in predictions.groupby(predictions.index.date):
        days[str(day)].update(group[["boosting", "ridge", "weekly"]].round(4).to_dict("list"))
    html = (ROOT / "dashboard/template.html").read_text(encoding="utf-8")
    series = json.dumps(days, allow_nan=False, separators=(",", ":"))
    (out / "demand_explorer.html").write_text(html.replace("__SERIES__",series), encoding="utf-8")
