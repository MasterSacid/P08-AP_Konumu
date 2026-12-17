"""Hocanın beş adımı tamamlanınca Teacher-validation içindeki P08 sonuçlarını yenile."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
TEACHER = PROJECT.parent / "btu-wireless-calibrated-ns3"
NS3 = PROJECT.parent / "ns-3.48"
OUTPUTS = (
    "P08_pilot.csv", "P08_pilot.csv.manifest.json", "P08_pilot_check.json",
    "P08_raw.csv", "P08_raw.csv.manifest.json", "P08_summary.csv",
)


def prepare(work):
    # student_pilot.py, matrisi ve diğer betikleri bu dizinlerde arıyor.
    for folder in ("scripts", "projects/P08", "ns3"):
        (work / folder).mkdir(parents=True)
    for script in ("run_matrix.py", "student_pilot.py", "validate_results.py", "aggregate_results.py"):
        shutil.copyfile(TEACHER / "scripts" / script, work / "scripts" / script)
    shutil.copytree(TEACHER / "calibration", work / "calibration")
    shutil.copyfile(HERE / "matrix.json", work / "projects/P08/matrix.json")
    shutil.copyfile(PROJECT / "btu-calibrated-wifi.cc", work / "ns3/btu-calibrated-wifi.cc")


def main():
    # Betiklerin dosya yollarında boşluk olmaması için geçici dizin kullan.
    with tempfile.TemporaryDirectory(prefix="P08-", dir="/tmp") as tmp:
        work = Path(tmp).resolve()
        prepare(work)
        matrix_args = [
            "--ns3-root", NS3, "--matrix", "projects/P08/matrix.json",
            "--calibration", "calibration/outputs/class_calibration_v2.json",
        ]
        steps = [
            ("run_matrix.py", *matrix_args, "--dry-run"),
            ("student_pilot.py", "--project", "P08", "--ns3-root", NS3),
            ("run_matrix.py", *matrix_args),
            ("validate_results.py", "results/P08_raw.csv"),
            ("aggregate_results.py", "results/P08_raw.csv", "--output", "results/P08_summary.csv"),
        ]
        for i, (script, *args) in enumerate(steps, 1):
            print(f"\n[{i}/5] {script} {' '.join(map(str, args))}", flush=True)
            subprocess.run([sys.executable, f"scripts/{script}", *args], cwd=work, check=True)

        # Altı dosyanın tamamı hazır olana kadar önceki sonuçlara dokunma.
        with tempfile.TemporaryDirectory(dir=HERE) as staging:
            for name in OUTPUTS:
                shutil.copyfile(work / "results" / name, Path(staging) / name)
            for name in OUTPUTS:
                (Path(staging) / name).replace(HERE / name)
        print(f"\nBeş adım tamamlandı. Sonuçlar güncellendi: {HERE}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Doğrulama durdu: {error}")
