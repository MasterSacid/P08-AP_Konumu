"""Hocanın çalıştırıcısından bağımsız P08 kabul ve karşılaştırma testleri."""

import csv
import json
import unittest
from decimal import Decimal
from hashlib import sha256
from math import isclose, isfinite
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
AP = {"center": (10, 6), "edge": (10, 0.5), "corner": (0.5, 0.5)}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def check_stations(row):
    """Her istemci kendi sabit konumunda olmalı ve hızlar toplamı tutmalı."""
    if int(row["n_sta"]) != 16 or len(row) != 92 or None in row.values():
        raise ValueError("Eksik veya fazla STA verisi")
    if (float(row["ap_x_m"]), float(row["ap_y_m"])) != AP[row["ap_placement"]]:
        raise ValueError("Yanlış AP konumu")
    total = 0.0
    for i in range(16):
        prefix = f"sta_{i}_"
        x, y = float(row[prefix + "x_m"]), float(row[prefix + "y_m"])
        if x != 1 + 6 * (i % 4) or not isclose(y, 1 + 10 * (i // 4) / 3, abs_tol=1e-8):
            raise ValueError(f"STA {i} konumu değişti")
        speed = float(row[prefix + "throughput_mbps"])
        if not isfinite(speed) or speed < 0 or not 0 <= float(row[prefix + "pdr_pct"]) <= 100:
            raise ValueError(f"STA {i} ölçümü geçersiz")
        total += speed
    if not isclose(total, float(row["aggregate_throughput_mbps"]), rel_tol=0, abs_tol=1e-6):
        raise ValueError("STA hızlarının toplamı uyuşmuyor")


class P08Tests(unittest.TestCase):
    def test_matrix_and_stations(self):
        matrix = json.loads((HERE / "matrix.json").read_text())
        expected = {(case["scenario_id"], case["args"]["apPlacement"],
                     case["args"]["modelLabel"], str(run))
                    for case in matrix["cases"] for run in matrix["runs"]}
        rows = read(HERE / "P08_raw.csv")
        self.assertEqual(len(rows), 30)
        self.assertEqual(len(expected), 30)
        self.assertEqual({(r["scenario_id"], r["ap_placement"], r["model_label"], r["run"])
                          for r in rows}, expected)
        for row in rows:
            self.assertEqual((row["project_id"], row["seed"]), ("P08", "20261005"))
            check_stations(row)

    def test_invalid_data(self):
        # Yalnızca bellekteki kopyayı boz. CSV dosyaları her zaman salt okunur.
        row = read(HERE / "P08_raw.csv")[0]
        for key in ("sta_0_x_m", "ap_x_m", "sta_1_pdr_pct", "aggregate_throughput_mbps"):
            with self.subTest(field=key), self.assertRaises(ValueError):
                check_stations({**row, key: "101"})
        with self.assertRaises(ValueError):
            check_stations({k: v for k, v in row.items() if k != "sta_15_y_m"})

    def test_pilot_and_manifests(self):
        pilot = json.loads((HERE / "P08_pilot_check.json").read_text())
        self.assertEqual(pilot["status"], "pilot_pass")
        full = read(HERE / "P08_raw.csv")
        rows = read(HERE / "P08_pilot.csv")
        self.assertEqual({r["scenario_id"] for r in rows}, set(pilot["scenarios"]))
        for row in rows:
            self.assertEqual(row["run"], "1")
            self.assertIn(row, full)
        for name, count in (("P08_pilot.csv", 2), ("P08_raw.csv", 30)):
            meta = json.loads((HERE / (name + ".manifest.json")).read_text())
            self.assertEqual((meta["status"], meta["run_count"]), ("complete", count))
            self.assertEqual(len(read(HERE / name)), count)
            self.assertEqual(meta["output_sha256"], sha256((HERE / name).read_bytes()).hexdigest())
            self.assertEqual(meta["starter_sha256"],
                             sha256((PROJECT / "btu-calibrated-wifi.cc").read_bytes()).hexdigest())
            if name == "P08_raw.csv":
                self.assertEqual(meta["matrix_sha256"], sha256((HERE / "matrix.json").read_bytes()).hexdigest())

    def test_raw_comparison(self):
        self.assertEqual((PROJECT / "P08_raw.csv").read_bytes(), (HERE / "P08_raw.csv").read_bytes())

    def test_summary_comparison(self):
        old = read(PROJECT / "Analizör/results/P08_summary.csv")
        new = read(HERE / "P08_summary.csv")
        self.assertEqual((len(old), len(new)), (6, 6))
        by_id = {r["scenario_id"]: r for r in new}
        self.assertEqual(len(by_id), 6)
        self.assertEqual(set(by_id), {r["scenario_id"] for r in old})
        for row in old:
            other = by_id[row["scenario_id"]]
            for key, value in row.items():
                if key.endswith(("_mean", "_sd", "_ci95")):
                    # Ders betiği 6, analiz betiği 9 ondalık basamak yazar.
                    self.assertLessEqual(abs(Decimal(value) - Decimal(other[key])),
                                         Decimal("0.0000005"), (row["scenario_id"], key))
                else:
                    self.assertEqual(value, other[key])


if __name__ == "__main__":
    unittest.main(verbosity=2)
