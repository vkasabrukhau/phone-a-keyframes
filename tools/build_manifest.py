#!/usr/bin/env python3
"""Build the key frame manifest for phone A from the room server's trial folders.

Run on the study Mac, not by the friend's agent:
    python3 tools/build_manifest.py "<study repo>/trials" skills/phone-a-keyframes/references

For each evaluation trial 1-30 it reads trials/trial_NNN/phone_A.jsonl (the log of
record) and lists every key frame the glasses announced to phone A (episode_start
carries the start frame, keyframe_meta the end frame) between the LAST server
"start" in that file and the "end" after it. Earlier runs logged under the same
trial number (trials 12 and 26: a dead run and aborted attempts) are listed
separately as other_run, not as part of the trial. A frame is in the trial when its
capture time, put on the phone clock with the glasses offset in clock.json, falls in
that window (an end frame can arrive just after "end"). Each frame is tied to the
phone's Events by trace_id and glasses capture time. No pixels are read.
"""
import csv, json, sys
from pathlib import Path


def load(path):
    out = []
    for line in path.open():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def trial_window(msgs):
    """Phone-clock window (ts_received) of the last server start and the end/abort after it."""
    starts = [m for m in msgs if m["type"] == "trial_control" and m["src"] == "server"
              and m["payload"].get("action") == "start"]
    last = starts[-1]
    t0 = last.get("ts_received", last["ts_sent"])
    t1 = None
    for m in msgs:
        if (m["type"] == "trial_control" and m["src"] == "server"
                and m["payload"].get("action") in ("end", "abort")
                and m.get("ts_received", m["ts_sent"]) > t0):
            t1 = m.get("ts_received", m["ts_sent"])
            break
    return t0, t1, len(starts)


def main(trials_dir, out_dir):
    trials_dir, out_dir = Path(trials_dir), Path(out_dir)
    rows = []
    for n in range(1, 31):
        folder = trials_dir / f"trial_{n:03d}"
        msgs = load(folder / "phone_A.jsonl")
        meta = json.loads((folder / "meta.json").read_text())
        t0, t1, n_starts = trial_window(msgs)
        g_off = json.loads((folder / "clock.json").read_text())["glasses_A"]["start"]["offset_ms"]
        events = [m for m in msgs if m["type"] == "event"]
        for m in msgs:
            p = m.get("payload") or {}
            if m["type"] == "episode_start" and "keyframe" in p:
                kid, which = p["keyframe"]["keyframe_id"], "start"
                capture = p["timing"]["capture"]
            elif m["type"] == "keyframe_meta":
                kid, which = p["keyframe_id"], "end"
                capture = p["timing"]["capture"]
            else:
                continue
            rx = m.get("ts_received", m["ts_sent"])
            cap_phone = capture + g_off
            in_trial = cap_phone >= t0 and (t1 is None or cap_phone <= t1)
            backs = [e["payload"] for e in events
                     if e["trace_id"] == m["trace_id"]
                     and e["payload"]["timing"].get("capture") == capture]
            rows.append({
                "trial": n,
                "condition_logged": meta.get("condition"),
                "run": "trial" if in_trial else "other_run",
                "keyframe_id": kid,
                "file": kid + ".jpg",
                "episode_frame": which,
                "trace_id": m["trace_id"],
                "glasses_capture_ms": capture,
                "phone_received_ms": rx,
                "events": "; ".join(
                    f'{e["action"]["verb"]}({e["action"]["object"]}, {e["action"]["location"]}) '
                    f'event_id={e["event_id"]}' for e in backs),
            })
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest.json").write_text(json.dumps(rows, indent=1) + "\n")
    with (out_dir / "manifest.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    in_t = [r for r in rows if r["run"] == "trial"]
    print(f"{len(rows)} key frame ids, {len(in_t)} inside trials 1-30, "
          f"{len(rows) - len(in_t)} from other runs; "
          f"{sum(1 for r in in_t if r['events'])} back an Event")


if __name__ == "__main__":
    main(*sys.argv[1:3])
