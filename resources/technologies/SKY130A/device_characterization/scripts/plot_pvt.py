#!/usr/bin/env python3
"""Generate PVT comparison plots from SKY130A gm/ID lookup tables."""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path("plots")
L_TARGET = 0.5
VDS_TARGET = 0.9
VSB_TARGET = 0.0

PLOTS = [
    ("gm_id_vs_vgs", "VGS", "gm_id",
     r"$V_{GS}$ (V)", r"$g_m/I_D$ (1/V)", False),
    ("idw_vs_gm_id", "gm_id", "id_w",
     r"$g_m/I_D$ (1/V)", r"$I_D/W$ (A/$\mu$m)", True),
    ("ft_vs_gm_id", "gm_id", "ft",
     r"$g_m/I_D$ (1/V)", r"$f_T$ (Hz)", True),
    ("gm_gds_vs_gm_id", "gm_id", "gm_gds",
     r"$g_m/I_D$ (1/V)", r"$g_m/g_{ds}$ (V/V)", True),
]


def load_curve(dev, corner, temp, xkey, ykey):
    path = Path("lut_pvt") / f"{dev}_01v8_{corner}_{temp}.npz"

    with np.load(path) as data:
        lengths = data["L"]
        vds = data["VDS"]
        vsb = data["VSB_MAG"]
        vgs = data["VGS"]

        il = int(np.argmin(np.abs(lengths - L_TARGET)))
        iv = int(np.argmin(np.abs(vds - VDS_TARGET)))
        ib = int(np.argmin(np.abs(vsb - VSB_TARGET)))

        x = vgs if xkey == "VGS" else data[xkey][il, :, iv, ib]
        y = data[ykey][il, :, iv, ib]

        return np.array(x), np.array(y), lengths[il], vds[iv], vsb[ib]


def plot_group(dev, group_name, conditions, title, labels):
    folder = OUT / group_name
    folder.mkdir(parents=True, exist_ok=True)

    for filename, xkey, ykey, xlabel, ylabel, ylog in PLOTS:
        fig, ax = plt.subplots(figsize=(8, 5.5))
        colors = plt.cm.viridis(np.linspace(0, 1, len(conditions)))

        for i, (corner, temp) in enumerate(conditions):
            x, y, length, vds, vsb = load_curve(
                dev, corner, temp, xkey, ykey
            )

            valid = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
            if np.count_nonzero(valid) < 2:
                print(f"WARNING: insufficient data: {dev} {corner} {temp}")
                continue

            xv, yv = x[valid], y[valid]
            order = np.argsort(xv)

            ax.plot(
                xv[order], yv[order],
                color=colors[i], linewidth=1.8,
                label=labels[i]
            )

        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(
            f"SKY130A {dev.upper()} — {filename.replace('_', ' ')}\n"
            f"{title}; L={L_TARGET:g} µm, "
            f"VDS={VDS_TARGET:g} V, VSB={VSB_TARGET:g} V"
        )

        if ylog:
            ax.set_yscale("log")

        ax.grid(True, which="both", alpha=0.3)
        ax.legend(fontsize=9)
        fig.tight_layout()

        output = folder / f"{dev}_{filename}.png"
        fig.savefig(output, dpi=180)
        plt.close(fig)
        print(f"Saved: {output}")


def main():
    temperatures = [-40, 27, 125]
    corners = ["tt", "ff", "ss", "fs", "sf"]

    for dev in ("nfet", "pfet"):
        plot_group(
            dev,
            "pvt_temperature",
            [("tt", t) for t in temperatures],
            "Corner TT — temperature comparison",
            [f"TT, {t} °C" for t in temperatures],
        )

        plot_group(
            dev,
            "pvt_corner",
            [(c, 27) for c in corners],
            "Temperature 27 °C — corner comparison",
            [c.upper() for c in corners],
        )

    print(f"\nPVT plots saved under: {OUT.resolve()}")


if __name__ == "__main__":
    main()
