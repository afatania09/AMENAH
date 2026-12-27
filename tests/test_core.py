import tempfile
import unittest
from pathlib import Path
from amenah.data import load_monthly, series_for
from amenah.forecast import predict, rolling_backtest
from amenah.inventory import Policy, simulate, compare_policies
from amenah.__main__ import demo


class TestData(unittest.TestCase):
    def test_aggregate(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "data.csv"
            p.write_text("month,product,quantity\n202501,A,2\n2025-01,A,3\n2025-02,A,4\n")
            self.assertEqual(series_for(load_monthly(p), "A"), [5, 4])

    def test_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "data.csv"
            p.write_text("month,product,quantity\n2025-01,A,-1\n")
            with self.assertRaises(ValueError):
                load_monthly(p)

    def test_gap(self):
        with self.assertRaises(ValueError):
            series_for([("A", "2025-01", 3), ("A", "2025-03", 4)], "A")


class TestForecast(unittest.TestCase):
    def test_no_future_leakage(self):
        r = rolling_backtest([1, 2, 3, 100], "naive", min_train=2)
        self.assertEqual(r["predicted"], [2, 3])
        self.assertEqual(r["actual"], [3, 100])

    def test_models(self):
        self.assertEqual(predict([2, 4, 6], "moving_average"), 4)
        self.assertEqual(predict(list(range(12)), "seasonal_naive"), 0)
        self.assertEqual(predict([2, 6], "exponential_smoothing", alpha=0.5), 4)

    def test_zero_denominator(self):
        self.assertIsNone(rolling_backtest([0, 0, 0], "naive", min_train=1)["wape"])


class TestInventory(unittest.TestCase):
    def test_conservation_and_delivery(self):
        r = simulate([3, 2, 1], [1, 1, 1], Policy(2, 5), initial_stock=3)
        self.assertEqual(r["rows"][0]["ordered"], 5)
        self.assertEqual(r["rows"][1]["received"], 5)
        for row in r["rows"]:
            self.assertEqual(row["opening"] + row["received"], row["fulfilled"] + row["closing"])
            self.assertEqual(row["demand"], row["fulfilled"] + row["unmet"])

    def test_stockout_and_pack(self):
        r = simulate([3], [2], Policy(2, 5, 4), initial_stock=0)
        self.assertEqual(r["fill_rate"], 0)
        self.assertEqual(r["outstanding"], 8)

    def test_paired_seed(self):
        p = {"a": Policy(10, 24), "b": Policy(10, 24)}
        result = compare_policies(p, runs=3, periods=10)
        self.assertEqual(result["a"], result["b"])
        self.assertEqual(result, compare_policies(p, runs=3, periods=10))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            simulate([2], [0], Policy(2, 5))

    def test_demo(self):
        r = demo(seed=9, runs=2)
        self.assertEqual(r["data_origin"], "synthetic only")
        self.assertEqual(len(r["forecast_backtest"]), 4)


if __name__ == "__main__":
    unittest.main()
