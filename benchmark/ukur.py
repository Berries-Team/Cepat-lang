#!/usr/bin/env python3
"""Ukur benchmark Vue-Lang jalur C: alloc/loop/loopdep/fib/array/hash/startup.

Pemakaian: python3 benchmark/ukur.py <label> <compiler-vue-elf64> <keluaran.csv> [reps]
Compiler membaca sementara/v5_masukan.vu dan menulis sementara/v5_keluaran.elf
(kontrak yang sama dengan jalankan.py lama). Output tiap mode diverifikasi
terhadap nilai yang diketahui; kegagalan verifikasi menghentikan pengukuran.
"""
import csv
import pathlib
import shutil
import statistics
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
OUT = BENCH / "bin"
MODES = ["alloc", "loop", "loopdep", "fib", "array", "hash", "startup"]
EXPECTED = {
    "alloc": "19999900000",
    "loop": "60000000100000000",
    "loopdep": "7405337737646722884",
    "fib": "9227465",
    "array": "18500000500000",
    "hash": "2232610483739542246",
    "startup": "0",
}


def build_vue(compiler: pathlib.Path, label: str) -> dict:
    built = {}
    for mode in MODES:
        shutil.copy(BENCH / f"{mode}.vu", ROOT / "sementara/v5_masukan.vu")
        elf = ROOT / "sementara/v5_keluaran.elf"
        if elf.exists():
            elf.unlink()
        r = subprocess.run([str(compiler)], cwd=ROOT, capture_output=True,
                           text=True, timeout=120)
        if r.returncode != 0 or not elf.exists():
            raise SystemExit(f"BUILD FAIL {mode}: rc={r.returncode} {r.stdout} {r.stderr}")
        dst = OUT / f"vue-{label}-{mode}"
        shutil.copy(elf, dst)
        dst.chmod(0o755)
        built[mode] = dst
    return built


def measure(cmd, reps):
    # satu pemanasan, tidak dihitung
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise SystemExit(f"RUN FAIL {cmd}: rc={r.returncode} {r.stdout} {r.stderr}")
    times = []
    output = r.stdout.strip()
    for _ in range(reps):
        t = time.perf_counter()
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)
        times.append(time.perf_counter() - t)
        if r.returncode != 0:
            raise SystemExit(f"RUN FAIL {cmd}: rc={r.returncode} {r.stdout} {r.stderr}")
        if r.stdout.strip() != output:
            raise SystemExit(f"OUTPUT BERUBAH {cmd}: {output!r} -> {r.stdout.strip()!r}")
    return statistics.median(times), min(times), output


def main():
    label = sys.argv[1]
    compiler = pathlib.Path(sys.argv[2]).resolve()
    csv_path = pathlib.Path(sys.argv[3])
    reps = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    OUT.mkdir(exist_ok=True)
    (ROOT / "sementara").mkdir(exist_ok=True)

    vue = build_vue(compiler, label)
    c_bins = {}
    for name, cc in [("gccO2", ["gcc", "-O2"]), ("clangO2", ["clang", "-O2"])]:
        dst = OUT / f"c-{name}"
        subprocess.run(cc + ["-o", str(dst), str(BENCH / "bench.c")], check=True)
        c_bins[name] = dst

    rows = []
    for mode in MODES:
        r = 30 if mode == "startup" else reps
        impls = [(f"vue-{label}", [str(vue[mode])]),
                 ("gccO2", [str(c_bins["gccO2"]), mode]),
                 ("clangO2", [str(c_bins["clangO2"]), mode])]
        for name, cmd in impls:
            med, mn, output = measure(cmd, r)
            if output != EXPECTED[mode]:
                raise SystemExit(f"OUTPUT SALAH {mode} {name}: {output} != {EXPECTED[mode]}")
            size = pathlib.Path(cmd[0]).stat().st_size
            rows.append([label, mode, name, r, f"{med:.6f}", f"{mn:.6f}", output, size])
            print(f"{label} {mode:8s} {name:14s} median={med*1000:10.3f} ms "
                  f"min={mn*1000:10.3f} ms out={output} bytes={size}", flush=True)
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fase", "mode", "impl", "reps", "median_sec", "min_sec",
                    "output", "binary_bytes"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
