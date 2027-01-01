# Industrial Energy Intelligence

**Energy data analytics portfolio · Project 01 · Ebuka Okonkwo**

Where should a steel plant look first to manage peak demand? I analyzed 35,040 quarter-hour readings from one plant in Gwangyang, South Korea. Of the 351 highest-demand intervals, **191 fell outside the maximum load category**. A peak alarm based only on that label would have missed more than half of these intervals.

[Read the executed notebook](notebooks/01_industrial_energy.ipynb) · [Download the offline dashboard](dashboard/demand_explorer.html) · [Review the input and licence](data/README.md) · [Compare forecasts](reports/scores.csv) · [Inspect the 20 highest readings](reports/top20.csv)

![Weekday and weekend demand curves and hourly heatmap](figures/profile.png)

## What the meter shows

| 2018 measure | Observed result |
|---|---:|
| Energy | 959,636.71 kWh |
| Mean demand | 109.55 kW |
| Highest 15-minute average | 628.72 kW |
| Annual load factor | 17.42% |
| Mean weekday energy | 3,227.97 kWh/day |
| Mean weekend energy | 1,126.30 kWh/day |

The peak occurred on Thursday 22 November from 09:30 to 09:45, during a period marked `Medium_Load`. The busiest day by total energy was 18 January. They illustrate different operational questions. To check for overlapping machine starts, begin with weekdays from 08:00 to noon and 13:00 to 17:00. These windows contained 286 of the 351 observations at or above the annual 99th percentile.

The source lists midnight after 23:45 under the same production date on all 365 days. The pipeline preserves the source column, interprets each time as an interval end, rolls these midnight records forward and groups by interval start. All 35,040 intervals then form a continuous year. The single zero was retained. See [audit results](reports/audit.json).

## How much warning can a day-ahead forecast give?

Every midnight the models predict the next 96 intervals using only previous complete days and calendar information. The September–October validation and November–December evaluation each include 61 days. Mean absolute error (MAE) measures the average magnitude of a miss. Root mean square error (RMSE) gives large mistakes more weight.

| November–December | MAE (kW) | RMSE (kW) | Daily peak MAE (kW) |
|---|---:|---:|---:|
| Same time last week | 50.89 | 97.50 | 153.62 |
| Ridge regression | 45.64 | 73.18 | 110.61 |
| Gradient boosting | 39.14 | 73.36 | 120.60 |

Boosting improved interval MAE by 23.08% relative to the weekly baseline. Its forecast at the annual peak still missed by 344.13 kW. For an operational trial, obtain planned equipment schedules and validate on another year. Energy intensity per tonne requires production data, and a financial estimate requires the plant tariff.

![Actual versus predicted power on the peak day](figures/peak.png)

## Explore the results

Open the [notebook](notebooks/01_industrial_energy.ipynb) for the engineering equations, assumptions and worked examples. For an interactive view, download [demand_explorer.html](dashboard/demand_explorer.html) using GitHub’s **Download raw file** button and open it locally in a browser. No server is required. Select 22 November to compare measured demand with the day-ahead predictions, then move the slider to 09:30.

| File | What to look for |
|---|---|
| [Daily totals](reports/daily.csv) | Energy, average power, daily peaks and load factor for all 365 days |
| [Forecasts](reports/forecasts.csv) | Measured power and three predictions for each evaluation interval |
| [Review list](reports/review.csv) | 78 unexpectedly large forecast deviations to investigate with plant logs |
| [Tariff scenarios](reports/tariff.csv) | Illustrative effect of reducing each monthly maximum by 5%. The plant’s actual tariff is unknown |

## Reproduce on Windows

From the repository root, use PowerShell with Python 3.12. These commands use the environment directly and require no change to the execution policy.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe run.py
Start-Process .\outputs\demand_explorer.html
```

On macOS or Linux use `python3.12 -m venv .venv` and replace the Windows interpreter path with `.venv/bin/python`. Open the generated HTML locally. For JupyterLab, install `jupyterlab` in the same environment and open the notebook. In VS Code select the project environment as the notebook kernel.

The original UCI archive is included under `data/raw/` for offline reproduction. If it is missing, the loader requests the [UCI ZIP](https://archive.ics.uci.edu/static/public/851/steel+industry+energy+consumption.zip) on first use. If access is restricted, supply the local file with `python run.py --input "path/to/archive.zip"`. No network is required for analysis once dependencies and the file are available. Test fixtures use a synthetic calendar and ten documented sample records.

## Project map

- `notebooks/` contains the self-contained worked analysis with assumptions, equations, sensitivity checks and interpretations.
- `src/` holds the acquisition, validation, forecasts, uncertainty calculations, figures and dashboard generator. The notebook includes the functions it uses so it can also run separately.
- `reports/` and `figures/` contain reference results for the supplied snapshot. A rerun writes to `outputs/`, leaving these reference results unchanged.
- `dashboard/` contains the interactive HTML file and its reusable template.
- `outputs/` is created on each run and includes daily totals, forecasts, interval review list, hypothetical charge table, charts and the dashboard. The review list has no verified fault labels.
- `tests/` covers the calendar, energy balance, invalid records, charge arithmetic, archive reading and future-data isolation.

## Data credit and project status

Sathishkumar V E, Changsun Shin and Yongyun Cho (2021). [Steel Industry Energy Consumption](https://doi.org/10.24432/C52G8C). UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived outputs include timestamp corrections, power calculations, summaries, visualizations and model estimates. The dataset licence applies to the source data. No separate code licence has been selected.

First working analysis. Next checks include metering conventions, the label definitions, an independent year and actual tariffs. See the [methodology](methodology.md).
