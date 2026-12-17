"""P08 ağ ölçümlerini karşılaştır ve aynı istatistikleri PNG ile CSV'ye yaz."""

import csv
from math import isfinite, sqrt
from statistics import mean, stdev

from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

from heatmap import CSV, PLACES, RESULTS, read_runs


# Her ölçüt için başlık ve ortalamada gösterilecek ondalık basamak sayısı.
METRICS = {
    "aggregate_throughput_mbps": ("Toplam throughput (Mbps)", 4),
    "pdr_pct": ("Paket teslim oranı (PDR, %)", 4),
    "jain_fairness": ("Jain adalet indeksi", 7),
    "mean_delay_ms": ("Ortalama gecikme (ms)", 3),
}
MODELS = {
    "P0-textbook": ("P0 · Ders kitabı", "#2654B5", "o", -0.16),
    "P1-calibrated": ("P1 · Kalibre edilmiş", "#007666", "s", 0.16),
}
INK, GRAY = "#15283c", "#455e72"


def summary(runs, metric):
    """Dersin aggregate_results.py betiğindeki yaklaşık %95 güven aralığı."""
    values = [float(row[metric]) for row in runs.values()]
    if not all(isfinite(v) and v >= 0 for v in values):
        raise ValueError(f"Geçersiz ölçüm: {metric}")
    if (metric == "pdr_pct" and max(values) > 100) or (metric == "jain_fairness" and max(values) > 1):
        raise ValueError(f"Ölçüm sınırı aşıldı: {metric}")
    sd = stdev(values)
    return mean(values), sd, 1.96 * sd / sqrt(len(values))


def summarize(groups):
    """Her model ve AP konumu için grafiğin ve CSV'nin ortak veri satırını hazırla."""
    rows = {}
    for key, runs in groups.items():
        row = {field: runs[1][field] for field in ("project_id", "scenario_id", "model_label", "ap_placement")}
        row["replicates"] = len(runs)
        for metric in METRICS:
            avg, sd, half_width = summary(runs, metric)
            row[f"{metric}_mean"] = avg
            row[f"{metric}_sd"] = sd
            row[f"{metric}_ci95"] = half_width
        rows[key] = row
    return rows


def write_summary(rows, path):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=next(iter(rows.values())).keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows.values():
            # Jain indeksindeki küçük farklar altı ondalıkta kaybolabilir.
            writer.writerow({k: f"{v:.9f}" if isinstance(v, float) else v for k, v in row.items()})


def panel(ax, rows, metric):
    title, digits = METRICS[metric]
    ax.set_title(title, loc="left", pad=15, fontsize=15, weight="bold", color=INK)
    ax.text(1.22, 1.09, "Ortalama", transform=ax.transAxes, ha="right",
            fontsize=11, color=GRAY, weight="bold")

    for index, place in enumerate(PLACES):
        for model, (_, color, marker, offset) in MODELS.items():
            row = rows[model, place]
            value, half_width = row[f"{metric}_mean"], row[f"{metric}_ci95"]
            y = index + offset
            ax.errorbar(value, y, xerr=half_width, fmt=marker, color=color, markersize=8,
                        elinewidth=2, capsize=5, capthick=1.6)
            # Sabit sütunda gösterilen sayılar birbirine yakın ortalamaları ayırt eder.
            ax.text(1.22, y, f"{value:.{digits}f}".replace(".", ","),
                    transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=11, weight="bold", color=color)

    ax.set_yticks(range(len(PLACES)), PLACES.values(), color=INK, fontsize=12)
    ax.set_ylim(2.48, -0.48)
    ax.margins(x=0.09)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    places = digits if metric == "jain_fairness" else digits - 1
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:.{places}f}".replace(".", ","))
    ax.tick_params(axis="x", labelsize=10, colors=GRAY)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="x", color="#dce5ed", linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)


def main():
    # Aynı CSV ve koşu kontrolleri. Doğrudan ağ genelindeki dört sütunu kullan.
    groups, _, _ = read_runs(CSV)
    rows = summarize(groups)
    fig = Figure(figsize=(16, 9), dpi=300)
    fig.text(0.043, 0.918, "AP yerleşimine göre ağ performansı",
             fontsize=23, weight="bold", color=INK)
    fig.text(0.043, 0.87, "P08   ·   20 × 12 m   ·   16 istemci   ·   Her senaryoda 5 tekrar",
             fontsize=12, color=GRAY)
    legend = [Line2D([], [], linestyle="none", marker=marker, markersize=9,
                     color=color, label=label) for label, color, marker, _ in MODELS.values()]
    fig.legend(handles=legend, loc="upper right", bbox_to_anchor=(0.97, 0.955),
               frameon=False, ncols=2, fontsize=12, labelcolor=INK, handletextpad=0.3)

    axes = fig.subplots(2, 2)
    fig.subplots_adjust(left=0.10, right=0.88, bottom=0.14, top=0.77, wspace=0.60, hspace=0.59)
    for ax, metric in zip(axes.flat, METRICS):
        panel(ax, rows, metric)

    fig.text(0.043, 0.038, "İşaretler ortalamayı, çizgiler yaklaşık %95 güven aralığını gösterir "
             "(±1,96 × s / √5).", size=11, color=GRAY)
    fig.text(0.955, 0.038, "Her grafiğin yatay ölçeği farklıdır.", ha="right", size=11, color=GRAY)
    RESULTS.mkdir(parents=True, exist_ok=True)
    output = RESULTS / "P08_comparison.png"
    fig.savefig(output, dpi=300)
    print(output)
    table = RESULTS / "P08_summary.csv"
    write_summary(rows, table)
    print(table)


if __name__ == "__main__":
    main()
