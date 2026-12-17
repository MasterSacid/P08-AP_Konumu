"""P08 için her model ve ölçütü üç AP konumunda yan yana göster."""

import csv
from math import isfinite
from pathlib import Path
from statistics import mean

from matplotlib.colors import Normalize
from matplotlib.figure import Figure


ANALIZOR = Path(__file__).resolve().parents[1]
CSV = ANALIZOR.parent / "P08_raw.csv"
RESULTS = ANALIZOR / "results"
MODELS = {"P0-textbook": "Ders kitabı modeli", "P1-calibrated": "Kalibre edilmiş model"}
PLACES = {"center": "Merkez", "edge": "Kenar", "corner": "Köşe"}
RUNS = {1, 2, 3, 4, 5}


def read_runs(path):
    """Her model ve konum için beş ayrı koşu ve sabit bir STA ızgarası bekle."""
    groups = {(model, place): {} for model in MODELS for place in PLACES}
    positions = {}
    aps = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            model, place, run = row["model_label"], row["ap_placement"], int(row["run"])
            if row["project_id"] != "P08" or row["n_sta"] != "16" or (model, place) not in groups:
                raise ValueError("P08 için iki model, üç AP konumu ve 16 istemci bekleniyor.")
            runs = groups[model, place]
            if run in runs or run not in RUNS:
                raise ValueError(f"Tekrarlanan veya geçersiz koşu: {model} / {place} / {run}")
            runs[run] = row
            ap = float(row["ap_x_m"]), float(row["ap_y_m"])
            if aps.setdefault(place, ap) != ap:
                raise ValueError(f"AP koordinatları değişiyor: {place}")
            for i in range(16):
                xy = float(row[f"sta_{i}_x_m"]), float(row[f"sta_{i}_y_m"])
                if positions.setdefault(i, xy) != xy:
                    raise ValueError(f"STA {i} koordinatları değişiyor.")

    for key, runs in groups.items():
        if runs.keys() != RUNS:
            raise ValueError(f"{key} için eksik koşular: {RUNS - runs.keys()}")
    if len(set(aps.values())) != 3:
        raise ValueError("Üç farklı AP konumu bekleniyor.")
    return groups, positions, aps


def averages(runs, positions, metric):
    """Aynı STA'nın beş ölçümünü kendi (x, y) konumunda ortala."""
    values = {}
    for i, xy in positions.items():
        samples = [float(row[f"sta_{i}_{metric}"]) for row in runs.values()]
        if not all(isfinite(v) and v >= 0 for v in samples) or (metric == "pdr_pct" and max(samples) > 100):
            raise ValueError(f"STA {i} için geçersiz ölçüm: {metric}")
        values[xy] = mean(samples)
    return values


def edges(coords, limit):
    # Komşu istemcilerin orta noktaları hücre sınırıdır. Oda duvarlarında kes.
    return [0] + [(a + b) / 2 for a, b in zip(coords, coords[1:])] + [limit]


def draw_pair(groups, positions, aps, metric, title, digits):
    maps = {
        model: {p: averages(groups[model, p], positions, metric) for p in PLACES}
        for model in MODELS
    }
    # Her ölçüt için P0'ın üç yerleşimindeki 48 ortalamayı referans al.
    reference = [v for grid in maps["P0-textbook"].values() for v in grid.values()]
    scale = Normalize(min(reference), max(reference))
    for model in MODELS:
        exponent = groups[model, "center"][1]["path_loss_exponent"]
        draw(model, exponent, maps[model], aps, metric, title, digits, scale)


def draw(model, exponent, maps, aps, metric, title, digits, scale):
    code = model[:2]
    xs = sorted({x for x, y in maps["center"]})
    ys = sorted({y for x, y in maps["center"]})
    if len(xs) != 4 or len(ys) != 4 or len(maps["center"]) != 16:
        raise ValueError("16 farklı konumdan oluşan 4 × 4 ızgara bekleniyor.")
    xe, ye = edges(xs, 20), edges(ys, 12)

    def number(value):
        return f"{value:.{digits}f}".replace(".", ",")

    ink, gray = "#15283c", "#455e72"
    fig = Figure(figsize=(17, 6.5), dpi=300)
    exponent = exponent.replace(".", ",")
    fig.text(0.048, 0.903, f"{code} — {title}", size=23, weight="bold", color=ink)
    fig.text(0.048, 0.845, f"{MODELS[model]}   ·   n = {exponent}   ·   5 tekrarın ortalaması",
             size=12, color=gray)
    fig.text(0.978, 0.902, "P08   /   AP YERLEŞİMİ", ha="right", weight="bold", color=gray)
    fig.text(0.978, 0.845, "20 × 12 m   ·   16 istemci", ha="right", size=12, color=gray)

    for panel, (place, name) in enumerate(PLACES.items()):
        ax = fig.add_axes([0.048 + 0.325 * panel, 0.274, 0.28, 0.44])
        grid = maps[place]
        data = [[grid[x, y] for x in xs] for y in ys]
        mesh = ax.pcolormesh(xe, ye, data, cmap="viridis", norm=scale,
                             edgecolors="white", linewidth=0.8)
        for j, row in enumerate(data):
            for i, value in enumerate(row):
                x, y = (xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2
                ax.text(x, y, number(value), ha="center", va="center", size=11,
                        weight="bold", color="white" if scale(value) < 0.46 else "#07141e")

        x_ap, y_ap = aps[place]
        ax.plot(x_ap, y_ap, "*", ms=21, color="#fa452d", mec="white", mew=1.5,
                clip_on=False, zorder=4, label="Erişim noktası (AP)")
        ax.set(xlim=(0, 20), ylim=(0, 12), aspect="equal", xlabel="X (m)", ylabel="Y (m)",
               xticks=range(0, 21, 4), yticks=range(0, 13, 3))
        ax.set_title(name, loc="left", weight="bold", color=ink, fontsize=16, pad=12)
        coords = f"AP ({x_ap:g} ; {y_ap:g}) m".replace(".", ",")
        ax.set_title(coords, loc="right", fontsize=11, color=gray, pad=12)
        ax.tick_params(colors=gray, length=0, pad=5)
        ax.spines[:].set_visible(False)

    fig.legend(*ax.get_legend_handles_labels(), loc="center left", bbox_to_anchor=(0.034, 0.088),
               frameon=False, fontsize=12, labelcolor=ink)
    bar = fig.colorbar(mesh, cax=fig.add_axes([0.25, 0.093, 0.51, 0.028]), orientation="horizontal")
    ticks = [scale.vmin + (scale.vmax - scale.vmin) * i / 4 for i in range(5)]
    bar.set_ticks(ticks, labels=[number(v) for v in ticks])
    bar.outline.set_visible(False)
    bar.ax.tick_params(colors=gray, length=0, pad=6, labelsize=11)
    fig.text(0.978, 0.08, "P0 ve P1 için ortak ölçek", ha="right", size=11, color=gray)
    output = RESULTS / f"{code}_{metric.split('_')[0]}.png"
    fig.savefig(output, dpi=300)
    print(output)


if __name__ == "__main__":
    groups, positions, aps = read_runs(CSV)
    RESULTS.mkdir(parents=True, exist_ok=True)
    draw_pair(groups, positions, aps, "throughput_mbps", "İstemci başına throughput (Mbps)", 4)
    draw_pair(groups, positions, aps, "pdr_pct", "Paket teslim oranı (PDR, %)", 3)
