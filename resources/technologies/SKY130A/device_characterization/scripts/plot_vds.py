#!/usr/bin/env python3
"""Generate VDS-dependence plots from SKY130A gm/ID lookup tables."""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path("plots/vds")
OUT.mkdir(parents=True, exist_ok=True)

VDS_TARGETS = [0.3, 0.6, 0.9, 1.2, 1.5]
L_TARGET = 0.5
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


def main():
    for dev in ("nfet", "pfet"):
        path = Path("lut") / f"{dev}_01v8_tt_27.npz"

        with np.load(path) as data:
            lengths = data["L"]
            vgs = data["VGS"]
            vds = data["VDS"]
            vsb = data["VSB_MAG"]

            il = int(np.argmin(np.abs(lengths - L_TARGET)))
            ib = int(np.argmin(np.abs(vsb - VSB_TARGET)))

            print(
                f"{dev.upper()}: L={lengths[il]:g} um, "
                f"TT, 27 C, VSB={vsb[ib]:.1f} V"
            )

            for filename, xkey, ykey, xlabel, ylabel, ylog in PLOTS:
                fig, ax = plt.subplots(figsize=(8, 5.5))
                colors = plt.cm.viridis(np.linspace(0, 1, len(VDS_TARGETS)))

                for j, target in enumerate(VDS_TARGETS):
                    iv = int(np.argmin(np.abs(vds - target)))

                    x = vgs if xkey == "VGS" else data[xkey][il, :, iv, ib]
                    y = data[ykey][il, :, iv, ib]

                    valid = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
                    if np.count_nonzero(valid) < 2:
                        continue

                    xv, yv = np.asarray(x)[valid], np.asarray(y)[valid]
                    order = np.argsort(xv)

                    ax.plot(
                        xv[order], yv[order],
                        color=colors[j], linewidth=1.8,
                        label=f"VDS = {vds[iv]:.2f} V"
                    )

                ax.set_xlabel(xlabel)
                ax.set_ylabel(ylabel)
                ax.set_title(
                    f"SKY130A {dev.upper()} — {filename.replace('_', ' ')}\n"
                    f"TT, 27 °C, L={lengths[il]:g} µm, "
                    f"VSB={vsb[ib]:.1f} V"
                )
                if ylog:
                    ax.set_yscale("log")

                ax.grid(True, which="both", alpha=0.3)
                ax.legend(fontsize=9)
                fig.tight_layout()

                output = OUT / f"{dev}_{filename}.png"
                fig.savefig(output, dpi=180)
                plt.close(fig)
                print(f"  Saved: {output}")

    print(f"\nAll plots saved in: {OUT.resolve()}")


if __name__ == "__main__":
    main()
