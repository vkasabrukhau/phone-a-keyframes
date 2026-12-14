---
name: phone-a-keyframes
description: Retrieve, check and sort the saved key frames on phone A of the transfusion case study (iPhone, app local.transfusion.EdgeApp) for evaluation trials 1-30, over USB on a Mac. Use when asked to find, pull, count or organise phone A's key frames; not for phone B, the glasses, or the room cameras.
---

# Phone A key frames

Phone A is unit A's iPhone (an iPhone 13 Pro Max) in a two-person simulated blood
transfusion study. Unit A's glasses send their phone one JPEG at the start and one at
the end of each hand-contact episode (a "key frame", 480x640). The study app saved
them on the phone in `Documents/Edge/keyframes/<keyframe_id>.jpg`, but only in builds
with `EVAL_RECORDING` on. The phone's logs, already on the study Mac, list which
key frames each trial produced: `references/manifest.json` (and `.csv`) is that list.
Your job is to find out which of those 255 trial frames are on the phone, copy them
off, sort them by trial, and report the gaps.

## Hard limits

- **Read only on the phone.** Copy from the app container; never copy to it, never
  delete, reinstall, update or launch the app. Deleting or reinstalling the app can
  destroy the only copy. If the app cannot be reached (see below), stop and report.
- **The pictures stay on this Mac.** They show study participants' hands and
  surroundings. Put the work folder outside any git repository and outside
  iCloud/Dropbox/OneDrive-synced folders (the macOS Desktop and Documents are often
  synced: check, or use e.g. `~/phone-a-keyframes-work`). Never commit, upload,
  attach, or paste them anywhere, and do not send them to any web service.
- **Do not open the images** (no viewing, describing or classifying them with a model)
  unless the person you work for explicitly asks you to and says the study owner
  agreed. Counting and sorting work from file names and the manifest alone.
- Do not edit `references/manifest*`; it comes from the study's logs of record.

## Steps

1. Requirements: a Mac with Xcode (for `xcrun devicectl`), phone A on USB, unlocked,
   "Trust this computer" accepted, Developer Mode on.
   `python3 scripts/keyframes.py devices` should list it as available/connected. If
   it shows up as unavailable or pairing fails, ask the person to unlock the phone
   and accept the prompts; do not try workarounds.
2. Pull: `python3 scripts/keyframes.py pull --device <name or UDID> --out <work dir>`.
   It refuses a non-empty `raw/`. If devicectl says the app or container is not found,
   the app may have been removed or its free 7-day signature may block access: stop
   and report that; do not reinstall anything.
3. Sort and check: `python3 scripts/keyframes.py organize --out <work dir>`. This
   writes `by_trial/trial_NNN/<capture ms>_<start|end>_<id>.jpg`,
   `by_trial/other_runs/`, `INDEX.csv` (every manifest row plus status and where it was
   copied) and `REPORT.md` (per-trial found/missing).
4. Report back with `REPORT.md`'s table, the trials with gaps, and the work dir path.

## Reading the result

- `run = trial` rows are the 255 frames of evaluation trials 1-30. `other_run` rows
  (13: trial 12's dead run and aborted attempt, trial 26's aborted attempt) were
  logged under the same trial number but are **not** part of those trials; keep them
  apart, as the script does.
- `events` says which confirmed action the frame backed, e.g.
  `pick_up(fluid_bag_other, None)`; empty means the frame backed no Event (most end
  frames and rejected candidates). Trials 19 and 21 have pick-ups of a distractor
  whose frames the study owner particularly wants checked.
- Gaps in trials 1-11 may be expected: the build used for those trials may have had
  recording off (unknown). Trials 12-30 used a build with recording on, so gaps there
  are worth stating plainly. Do not guess why a frame is missing.
- Files on the phone that are not in the manifest are from pilot and tuning runs;
  the script leaves them in `raw/` and only counts them.
- Time fields are milliseconds since the Unix epoch on the glasses' clock
  (`glasses_capture_ms`) or the phone's clock (`phone_received_ms`).

## Done when

`REPORT.md` exists for a full pull, every one of the 255 trial frames is marked found,
missing or not a JPEG in `INDEX.csv`, the phone is unchanged, and the person has the
report and the work dir path. Hand the folder to the study owner as they direct.
