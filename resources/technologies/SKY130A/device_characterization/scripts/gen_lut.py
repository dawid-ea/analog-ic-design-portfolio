#!/usr/bin/env python3
"""gm/ID lookup tables for SKY130A using ngspice.

One .npz file is generated for each (device, corner, temperature) combination,
with axes [L, VGS, VDS, VSB_MAG]. PMOS voltages and currents are stored
as magnitudes. The testbench structure follows B. Murmann's starter kit.

The default library is the binned model library:
$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice
(consistent with the gm/ID tables in SkillSurf, Chapter 6).
"""
import argparse
import os
import subprocess
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np


# ---------------- sweep grid ----------------
L = [
    0.15, 0.16, 0.17, 0.18, 0.19, 0.2, 0.25, 0.3, 0.4, 0.5,
    0.6, 0.7, 0.8, 1, 1.5, 2, 3, 4, 5,
]                                               # um
W = 5.0                                         # um, one finger
VSB = [0.0, 0.2, 0.4]                           # V, reverse-bias magnitude
VGS_STEP, VDS_STEP = 0.01, 0.025                # DC sweep
NVGS_STEP, NVDS_STEP = 0.025, 0.1               # noise sweep grid
VMAX = 1.8
SCRIPT_VERSION = "1.2"
VDB_MAX = VGB_MAX = 1.98                       # V, operating envelope: VDD,max = 1.8 V + 10%

OP = [
    "id", "vth", "vdsat", "gm", "gmbs", "gds",
    "cgg", "cgs", "cgd", "cgb", "cdd", "css",
    "cgso", "cgdo", "capbd", "capbs",
]


def default_library():
    """Return the path to the binned SKY130 library used by SkillSurf."""
    pdk_root = os.environ.get("PDK_ROOT", "/foss/pdks")
    return str(
        Path(pdk_root) / "sky130A" / "libs.tech" / "ngspice" / "sky130.lib.spice"
    )


def axis(step):
    return np.round(np.arange(0, VMAX + step / 2, step), 4)


def deck(cfg, l, noise):
    s = -1 if cfg["dev"].startswith("pfet") else 1
    dev = "sky130_fd_pr__" + cfg["dev"]
    m = f"m.xm1.m{dev}"

    head = f"""* {cfg['dev']} L={l}
.lib "{cfg['lib']}" {cfg['corner']}
.temp {cfg['temp']}
vg g 0 dc 0 ac 1
vd d 0 dc 0
vb b 0 dc 0
hn n 0 vd 1
XM1 d g 0 b {dev} L={l} W={W} nf=1 ad={W*0.29} as={W*0.29} pd={2*(W+0.29)} ps={2*(W+0.29)} nrd={0.29/W} nrs={0.29/W} sa=0 sb=0 sd=0 mult=1 m=1
"""

    c = [".control", "set wr_singlescale", "set wr_vecnames", "set numdgt=7"]

    if not noise:
        c.append("save " + " ".join(f"@{m}[{p}]" for p in OP))
        for i, vsb in enumerate(VSB):
            c += [
                f"alter vb dc = {-s * vsb}",
                f"dc vg 0 {s*VMAX} {s*VGS_STEP} vd 0 {s*VMAX} {s*VDS_STEP}",
                "wrdata dc%d.txt " % i + " ".join(f"@{m}[{p}]" for p in OP),
                "destroy all",
            ]
    else:
        # Sweep order: VSB, then VDS, then VGS. Noise is evaluated at 1 Hz.
        for vsb in VSB:
            c.append(f"alter vb dc = {-s * vsb}")
            for vds in axis(NVDS_STEP):
                c.append(f"alter vd dc = {s * vds}")
                for vgs in axis(NVGS_STEP):
                    c += [
                        f"alter vg dc = {s * vgs}",
                        "noise v(n) vg lin 1 1 1 1",
                        "setplot noise1",
                        f"wrdata noise.txt onoise.{m}.id onoise.{m}.1overf",
                        "set appendwrite",
                        "unset wr_vecnames",
                        "destroy all",
                    ]

    c += [".endc", ".end"]
    return head + "\n".join(c) + "\n"


def run(cfg, l, noise, d):
    # Use the user's .spiceinit (current directory, then HOME) and append the required options.
    user = next(
        (p for p in (Path(".spiceinit"), Path.home() / ".spiceinit") if p.is_file()),
        None,
    )
    init = user.read_text() if user else "set ng_nomodcheck\n"
    Path(d, ".spiceinit").write_text(
        init + "\nset ngbehavior=hsa\nset num_threads=1\n"
    )
    Path(d, "tb.spice").write_text(deck(cfg, l, noise))

    r = subprocess.run(
        ["ngspice", "-b", "tb.spice"],
        cwd=d,
        capture_output=True,
        text=True,
    )
    log = r.stdout[-2000:] + r.stderr[-2000:]
    full = r.stdout + "\n" + r.stderr
    errors = [
        x for x in full.splitlines()
        if x.lstrip().lower().startswith(("error", "fatal"))
    ]
    if errors:
        raise RuntimeError(
            f"ngspice log errors (L={l}):\n" + "\n".join(errors[:10])
        )
    if r.returncode != 0:
        raise RuntimeError(
            f"ngspice exited with return code {r.returncode} (L={l}):\n{log}"
        )
    return log


def one_length(job):
    cfg, l = job
    nvg, nvd = len(axis(VGS_STEP)), len(axis(VDS_STEP))
    out = {
        p: np.empty((nvg, nvd, len(VSB)), dtype=np.float32)
        for p in OP
    }

    with tempfile.TemporaryDirectory() as d:
        log = run(cfg, l, False, d)

        for i in range(len(VSB)):
            f = Path(d, f"dc{i}.txt")
            if not f.exists():
                raise RuntimeError(f"ngspice failed (L={l}):\n{log}")
            a = np.loadtxt(f, skiprows=1)
            if a.shape != (nvg * nvd, len(OP) + 1):
                raise RuntimeError(
                    f"incomplete data (L={l}): {a.shape}\n{log}"
                )
            for k, p in enumerate(OP):
                # VGS is the inner sweep: wrdata writes VDS first, then VGS.
                out[p][:, :, i] = a[:, k + 1].reshape(nvd, nvg).T

        if cfg["noise"]:
            ng, nd = len(axis(NVGS_STEP)), len(axis(NVDS_STEP))
            log = run(cfg, l, True, d)
            f = Path(d, "noise.txt")
            if not f.exists():
                raise RuntimeError(f"noise simulation failed (L={l}):\n{log}")
            a = np.loadtxt(f, skiprows=1)
            if a.shape != (len(VSB) * nd * ng, 3):
                raise RuntimeError(
                    f"incomplete noise data (L={l}): {a.shape}\n{log}"
                )
            # wrdata returns densities in A/sqrt(Hz); squaring gives PSD in A^2/Hz.
            # sfl is the flicker-noise component evaluated at 1 Hz.
            for name, col in (("sth", -2), ("sfl", -1)):
                out[name] = (
                    a[:, col] ** 2
                ).reshape(len(VSB), nd, ng).transpose(2, 1, 0).astype(np.float32)

    bad = [k for k, v in out.items() if not np.isfinite(v).all()]
    if bad:
        raise RuntimeError(f"NaN or infinite values found (L={l}): {bad}")

    print(
        f"  {cfg['dev']} {cfg['corner']} {cfg['temp']}C  L={l} done",
        flush=True,
    )
    return out


def generate(cfg, lengths, pool, outdir):
    res = pool.map(one_length, [(cfg, l) for l in lengths])
    data = {k: np.stack([r[k] for r in res]) for k in res[0]}

    # Total capacitances: overlap capacitances are added to cgg; junction
    # capacitances are also included in cdd and css.
    cgso, cgdo = data["cgso"], data["cgdo"]
    data["cgg_tot"] = data["cgg"] + cgso + cgdo
    data["cgs_tot"] = -data["cgs"] + cgso
    data["cgd_tot"] = -data["cgd"] + cgdo
    data["cdd_tot"] = data["cdd"] + data["capbd"] + cgdo
    data["css_tot"] = data["css"] + data["capbs"] + cgso

    if cfg["dev"].startswith("pfet"):
        data["id"] = np.abs(data["id"])
        data["vth"] = np.abs(data["vth"])
        data["vdsat"] = np.abs(data["vdsat"])

    # Derived quantities: NaN where they are not meaningful (VDS=0 or negligible current).
    i_d = np.abs(data["id"])
    off = i_d < 1e-12
    off[:, :, 0, :] = True
    with np.errstate(divide="ignore", invalid="ignore"):
        for name, val in (
            ("gm_id", data["gm"] / i_d),              # 1/V
            ("gm_gds", data["gm"] / data["gds"]),     # V/V
            ("id_w", i_d / W),                       # A/um
            ("ft", data["gm"] / (2 * np.pi * data["cgg_tot"])),  # Hz
        ):
            data[name] = np.where(off, np.nan, val).astype(np.float32)

    # Voltage masks; these do not constitute a complete operating-point validity check.
    vsb = np.array(VSB)[None, :]
    for suffix, vgs_ax, vds_ax in (
        ("", axis(VGS_STEP), axis(VDS_STEP)),
        ("_noise", axis(NVGS_STEP), axis(NVDS_STEP)),
    ):
        data["valid_vdb" + suffix] = (
            vds_ax[:, None] + vsb <= VDB_MAX + 1e-9
        )                                                       # [VDS, VSB]
        data["valid_vgb" + suffix] = (
            vgs_ax[:, None] + vsb <= VGB_MAX + 1e-9
        )                                                       # [VGS, VSB]

    ver_result = subprocess.run(
        ["ngspice", "-v"], capture_output=True, text=True
    )
    ver = next(
        (x for x in ver_result.stdout.splitlines() if "ngspice-" in x),
        "",
    ).strip("* ")

    f = Path(outdir, f"{cfg['dev']}_{cfg['corner']}_{cfg['temp']}.npz")
    np.savez_compressed(
        f,
        **data,
        L=np.array(lengths),
        VGS=axis(VGS_STEP),
        VDS=axis(VDS_STEP),
        VSB_MAG=np.array(VSB),
        VGS_NOISE=axis(NVGS_STEP),
        VDS_NOISE=axis(NVDS_STEP),
        W=W,
        TEMP_C=cfg["temp"],
        CORNER=cfg["corner"],
        DEVICE=cfg["dev"],
        LIB=os.path.realpath(cfg["lib"]),
        NGSPICE=ver,
        NOISE_FREQ_HZ=1.0,
        SCRIPT_VERSION=SCRIPT_VERSION,
    )
    print("written", f, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", nargs="+", default=["nfet_01v8", "pfet_01v8"])
    ap.add_argument("--corner", nargs="+", default=["tt"])
    ap.add_argument("--temp", nargs="+", type=int, default=[27])
    ap.add_argument("--L", nargs="+", type=float, default=L)
    ap.add_argument("--no-noise", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--out", default="lut")
    ap.add_argument("--lib", default=default_library())
    a = ap.parse_args()

    lib_path = Path(a.lib).expanduser()
    if not lib_path.is_file():
        ap.error(
            f"library not found: {lib_path} "
            "(check PDK_ROOT or specify --lib)"
        )

    if a.jobs is None or a.jobs < 1:
        ap.error("--jobs must be an integer >= 1")

    allowed_devices = {"nfet_01v8", "pfet_01v8"}
    invalid_devices = sorted(set(a.dev) - allowed_devices)
    if invalid_devices:
        ap.error(f"unsupported devices: {', '.join(invalid_devices)}")

    allowed_corners = {"tt", "ff", "ss", "fs", "sf"}
    invalid_corners = sorted(set(a.corner) - allowed_corners)
    if invalid_corners:
        ap.error(f"unsupported corners: {', '.join(invalid_corners)}")

    Path(a.out).mkdir(parents=True, exist_ok=True)

    with Pool(a.jobs) as pool:
        for dev in a.dev:
            for corner in a.corner:
                for temp in a.temp:
                    cfg = {
                        "dev": dev,
                        "corner": corner,
                        "temp": temp,
                        "lib": str(lib_path.resolve()),
                        "noise": not a.no_noise,
                    }
                    generate(cfg, a.L, pool, a.out)


if __name__ == "__main__":
    main()
