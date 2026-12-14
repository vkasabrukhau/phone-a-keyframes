# phone-a-keyframes

A Codex skill for pulling the saved key frames off phone A of the transfusion case
study and sorting them by trial, plus a ready-to-paste Codex goal.

- `skills/phone-a-keyframes/`: the skill (`SKILL.md`, `agents/openai.yaml`, the
  script, and the manifest of the 255 trial key frames plus 13 from other runs)
- `GOAL.md`: the `/goal` text
- `tools/build_manifest.py`: how the manifest was made from the study logs (run by
  the study owner, not needed for retrieval)

Install for Codex (user-wide):

```sh
mkdir -p ~/.codex/skills && cp -R skills/phone-a-keyframes ~/.codex/skills/
```

or keep it per-project by copying it to `.agents/skills/` in the folder Codex runs
in. Restart Codex, then use `$phone-a-keyframes` or the goal in `GOAL.md`.

Needs: macOS with Xcode command-line tools (`xcrun devicectl`), Python 3, phone A
on USB, unlocked and trusted.

The images are study data: they never go into this repository (see `.gitignore`).
