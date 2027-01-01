# Meter data and attribution

Sathishkumar V E, Changsun Shin and Yongyun Cho (2021). *Steel Industry Energy Consumption*. UCI Machine Learning Repository. [DOI 10.24432/C52G8C](https://doi.org/10.24432/C52G8C) · [UCI catalogue](https://archive.ics.uci.edu/dataset/851/steel+industry+energy+consumption) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The catalogue describes 35,040 records from a steel plant in Gwangyang, South Korea. The expected CSV has 11 columns including the timestamp and load category. Using the CSV directly keeps the date field, which UCI classifies separately from model features.

The small file in `sample/` contains the first ten readings transcribed from the [Engee engineering example](https://engee.com/helpcenter/stable/en/interactive-scripts/data_analysis/Data_school_1.html) and [companion table](https://engee.com/helpcenter/stable/en/interactive-scripts/data_analysis/Engeneering_Data.html), consulted 1 January 2027. Column punctuation follows the CSV and numeric formatting has been standardized. Use this excerpt only to check the pipeline. It covers one load category over 2.5 hours. All ten parsed rows agree with the user-supplied UCI archive.

## Field guide

| CSV field | Interpretation | Check |
|---|---|---|
| date | Plant clock as recorded, day/month/year hour:minute | Keep file order and test the midnight convention |
| Usage_kWh | Active energy in kWh | Finite and nonnegative. Retain genuine zeros |
| Lagging_Current_Reactive.Power_kVarh | Lagging reactive energy in kvarh | Check separately from leading energy |
| Leading_Current_Reactive_Power_kVarh | Leading reactive energy in kvarh | Check separately from lagging energy |
| CO2(tCO2) | Unresolved unit | Catalogue lists ppm while the header suggests tonnes. Exclude from emissions estimates |
| Lagging_Current_Power_Factor | Lagging power factor in percent | Accept 0 through 100 |
| Leading_Current_Power_Factor | Leading power factor in percent | Accept 0 through 100 |
| NSM | Seconds from midnight | Compare to recorded clock |
| WeekStatus | Weekday or weekend | Check against source date |
| Day_of_week | Weekday name | Check against source date |
| Load_Type | Recorded load category | Count categories. Exclude from future-facing features |

Keep raw inputs in `data/raw/`. The loader accepts a CSV or a ZIP containing exactly one matching CSV. It records the byte hash of the CSV, source and audit time. An audit time for a local input is not a retrieval date. Preserve the source file and record its acquisition date separately when supplied manually.

## Input used for this run

The ZIP used here was supplied on 1 January 2027. The original retrieval date is unknown. The only member was `Steel_industry_data.csv` (2,731,389 bytes). Its SHA-256 is `9b1cee6f9cb9cd9df2b95814ca90a9a2ff15b7f5f1fba0fae3c643e82072eacc`. The archive SHA-256 is `d82d28b33780ff1582507fcf08ae764ff648af459d58234370c551e62aadeaef`. These identify the input used here. They do not independently authenticate its origin.

The 365 midnight adjustments, power conversions and aggregates are derived work. The unchanged CSV is bundled in the [original archive](raw/steel+industry+energy+consumption.zip) under CC BY 4.0 for offline reproduction. Other local raw inputs are ignored by Git.
