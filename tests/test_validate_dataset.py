import tempfile
import unittest
from pathlib import Path
import pandas as pd
from scripts.validate_dataset import REQUIRED_COLUMNS, validate_dataset

class DatasetValidationTests(unittest.TestCase):
    def setUp(self):
        rows = []
        for i in range(10_000):
            rows.append([
                2025, 15_000_000 + i, f"Customer{i}", 650, "France",
                "Female" if i % 2 else "Male", 38, 5, 100000.0, 1,
                i % 2, (i // 2) % 2, 100000.0, int(i % 5 == 0)
            ])
        self.df = pd.DataFrame(rows, columns=REQUIRED_COLUMNS)
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "fixture.csv"
        self.df.to_csv(self.path, index=False)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_fixture_passes(self):
        result = validate_dataset(self.path)
        self.assertTrue(result["all_checks_pass"])
        self.assertEqual(result["dataset"]["rows"], 10_000)
        self.assertEqual(result["overall"]["exits"], 2_000)

    def test_duplicate_customer_id_is_detected(self):
        self.df.loc[1, "CustomerId"] = self.df.loc[0, "CustomerId"]
        self.df.to_csv(self.path, index=False)
        result = validate_dataset(self.path)
        self.assertFalse(result["checks"]["duplicate_customer_ids_zero"])

    def test_missing_cell_is_detected(self):
        self.df.loc[0, "Balance"] = None
        self.df.to_csv(self.path, index=False)
        result = validate_dataset(self.path)
        self.assertFalse(result["checks"]["missing_cells_zero"])

if __name__ == "__main__":
    unittest.main()
