from io import BytesIO
import unittest
from zipfile import ZipFile
import numpy as np
import pandas as pd

from src.acquire import extract_csv, load, NAME
from src.analysis import audit, E, PF, summarize
from src.forecast import features
from src.diagnostics import tariff_screen


def fixture():
    # Synthetic calendar for unit tests only. No network or private input needed.
    t = pd.date_range("2018-01-01", periods=35040, freq="15min")
    end = t + pd.Timedelta(minutes=15)
    sample, _ = load(sample=True)
    df = pd.concat([sample]*3504, ignore_index=True)
    df["date"] = t.strftime("%d/%m/%Y ") + end.strftime("%H:%M")
    df["NSM"] = end.hour*3600 + end.minute*60
    df["Day_of_week"] = t.day_name()
    df["WeekStatus"] = np.where(t.weekday < 5,"Weekday","Weekend")
    df[E] = 2.5
    return df


class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = fixture()
        cls.report, cls.df = audit(cls.raw)

    def test_clock(self):
        self.assertEqual(self.report["midnight_adjustments"],365)
        self.assertEqual(str(self.df.interval_start.iloc[95]),"2018-01-01 23:45:00")
        self.assertEqual(str(self.df.interval_end.iloc[-1]),"2019-01-01 00:00:00")

    def test_energy_balance(self):
        daily, summary = summarize(self.df)
        self.assertEqual(summary["energy_kwh"],87600)
        self.assertTrue(daily.energy_kwh.eq(240).all())
        self.assertEqual(summary["peak_kw"],10)
        self.assertEqual(summary["load_factor"],1)

    def test_missing_row(self):
        report, df = audit(self.raw.drop(90))
        self.assertIsNone(df)
        self.assertEqual(report["checks"]["irregular_steps"],1)

    def test_bad_values(self):
        x = self.raw.copy()
        x.loc[5,E], x.loc[6,PF[0]], x.loc[7,E] = -1, 105, np.nan
        checks = audit(x)[0]["checks"]
        for key in ("negative_energy","invalid_power_factor","missing_cells"):
            self.assertEqual(checks[key],1)

    def test_repeated_row(self):
        x = self.raw.copy()
        x.loc[3] = x.loc[2]
        self.assertEqual(audit(x)[0]["checks"]["duplicate_timestamps"],1)

    def test_zero_kept(self):
        x = self.raw.copy()
        x.loc[12,E] = 0
        info, df = audit(x)
        self.assertEqual(info["zeros"],1)
        self.assertEqual(df.demand_kw.iloc[12],0)

    def test_no_same_day_leakage(self):
        kw = self.df.set_index("interval_start").demand_kw.copy()
        first = features(kw).loc["2018-11-15"]
        kw.loc["2018-11-15":] = 501
        pd.testing.assert_frame_equal(first, features(kw).loc["2018-11-15"])
        self.assertEqual(len(first),96)

    def test_charge(self):
        self.assertAlmostEqual(tariff_screen(self.df, [10]).gross_difference.iloc[0],60)

    def test_archive(self):
        b = BytesIO()
        with ZipFile(b, "w") as z:
            z.writestr(NAME,b"test")
        self.assertEqual(extract_csv(b.getvalue()),b"test")

    def test_partial_sample_rejected(self):
        self.assertIsNone(audit(load(sample=True)[0])[1])


if __name__ == "__main__":
    unittest.main()
