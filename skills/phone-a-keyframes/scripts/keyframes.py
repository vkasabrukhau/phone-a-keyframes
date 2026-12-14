#!/usr/bin/env python3
"""Pull phone A's saved key frames over USB and sort them by trial, without opening them.

    keyframes.py devices
    keyframes.py pull --device <UDID or name> --out <work dir>
    keyframes.py organize --out <work dir>

pull copies Documents/Edge/keyframes from the study app (local.transfusion.EdgeApp)
into <work dir>/raw. organize checks each file against references/manifest.json,
copies the trial frames into <work dir>/by_trial/trial_NNN/, and writes INDEX.csv and
REPORT.md. Image contents are never decoded beyond checking the JPEG header.
"""
import argparse, csv, json, shutil, subprocess, sys
from collections import defaultdict
from pathlib import Path

BUNDLE = "local.transfusion.EdgeApp"
SOURCE = "Documents/Edge/keyframes"
MANIFEST = Path(__file__).resolve().parent.parent / "references" / "manifest.json"


def devices(_):
    sys.exit(subprocess.call(["xcrun", "devicectl", "list", "devices"]))


def pull(a):
    out = Path(a.out).expanduser().resolve()
    raw = out / "raw"
    if raw.exists() and any(raw.iterdir()):
        sys.exit(f"{raw} is not empty; pick a new --out (nothing was overwritten)")
    raw.mkdir(parents=True, exist_ok=True)
    cmd = ["xcrun", "devicectl", "device", "copy", "from", "--device", a.device,
           "--domain-type", "appDataContainer", "--domain-identifier", BUNDLE,
           "--source", SOURCE, "--destination", str(raw)]
    print("+", " ".join(cmd))
    rc = subprocess.call(cmd)
    if rc:
        sys.exit(rc)
    # devicectl may place the folder itself inside the destination
    nested = raw / "keyframes"
    if nested.is_dir():
        for f in nested.iterdir():
            f.rename(raw / f.name)
        nested.rmdir()
    n = sum(1 for f in raw.iterdir() if f.suffix == ".jpg")
    print(f"pulled {n} .jpg files into {raw}")


def organize(a):
    out = Path(a.out).expanduser().resolve()
    raw = out / "raw"
    if not raw.is_dir():
        sys.exit(f"no {raw}; run pull first (or put the copied keyframes folder's files there)")
    rows = json.loads(MANIFEST.read_text())
    on_phone = {f.name: f for f in raw.iterdir() if f.is_file()}
    listed = {r["file"] for r in rows}
    dest_root = out / "by_trial"
    per = defaultdict(lambda: {"want": 0, "found": 0, "bad": 0, "missing": []})
    index = []
    for r in rows:
        f = on_phone.get(r["file"])
        ok = f is not None and f.read_bytes()[:3] == b"\xff\xd8\xff"
        status = "found" if ok else ("not_jpeg" if f else "missing")
        copied = ""
        if r["run"] == "trial":
            s = per[r["trial"]]
            s["want"] += 1
            if ok:
                s["found"] += 1
            elif f:
                s["bad"] += 1
            else:
                s["missing"].append(r["keyframe_id"])
        if ok:
            sub = f"trial_{r['trial']:03d}" if r["run"] == "trial" else f"other_runs/trial_{r['trial']:03d}"
            d = dest_root / sub
            d.mkdir(parents=True, exist_ok=True)
            name = f"{r['glasses_capture_ms']}_{r['episode_frame']}_{r['keyframe_id']}.jpg"
            shutil.copy2(f, d / name)
            copied = str((d / name).relative_to(out))
        index.append({**r, "status": status, "copied_to": copied})
    with (out / "INDEX.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(index[0]))
        w.writeheader()
        w.writerows(index)
    unlisted = sorted(n for n in on_phone if n not in listed)
    want = sum(s["want"] for s in per.values())
    found = sum(s["found"] for s in per.values())
    lines = ["# Phone A key frames: retrieval report", "",
             f"Trials 1-30: {found} of {want} logged key frames found on the phone.",
             f"Files on the phone not in the manifest (pilots, tuning, other sessions; left in raw/, not sorted): {len(unlisted)}",
             "", "| trial | logged | found | not a JPEG | missing |", "|---|---|---|---|---|"]
    for t in range(1, 31):
        s = per[t]
        lines.append(f"| {t} | {s['want']} | {s['found']} | {s['bad']} | {len(s['missing'])} |")
    gaps = [t for t in range(1, 31) if per[t]["found"] < per[t]["want"]]
    lines += ["", "Trials with gaps: " + (", ".join(map(str, gaps)) if gaps else "none")]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("devices").set_defaults(fn=devices)
    p = sub.add_parser("pull"); p.add_argument("--device", required=True); p.add_argument("--out", required=True); p.set_defaults(fn=pull)
    o = sub.add_parser("organize"); o.add_argument("--out", required=True); o.set_defaults(fn=organize)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
