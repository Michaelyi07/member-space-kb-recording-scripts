# Knowledge Base Backend Recording Scripts

Six screen-recording scripts (each 120–240 seconds) for knowledge-base administrators, plus the fictional demo-data set. All content is fictional; no real persons, companies or identifiers appear anywhere.

## Contents

| Path | Description |
|---|---|
| `docs/recording_scripts.md` | The six scripts, each a six-column shot table (镜头序号 / 画面 / 操作 / 旁白全文 / 字幕要点 / 时长秒数), a terminology sheet, and a timing roll-up |
| `docs/demo_data.md` | Fictional demo data: 5 knowledge entries, 1 SOP, 1 departing-employee handover draft, plus AI-generated questions used in scenario 6 |
| `verify/check_ac.py` | Mechanical checker that parses both documents and asserts every acceptance criterion |
| `evidence/verification_log.md` | Real command runs and raw output with environment versions |

## How to verify

```bash
python verify/check_ac.py
```

Exit code 0 = all assertions pass. The script checks:

1. Exactly 6 scenarios; each scenario's duration column sums to 120–240 seconds (and matches the declared roll-up).
2. Scenario 5 contains a shot that both selects the major-edit type and ticks the roles to notify.
3. Scenario 6 contains a row-level confirm-before-storage shot.
4. Demo data: exactly 5 entries + 1 SOP + 1 handover draft; masking scan finds no phone-number/email patterns or real brand names.
5. Per scenario: at least one magnify highlight and one pause marker; the six table headers appear verbatim 6 times.
6. Verbatim terminology check against the order's named nouns.

Requirements: Python 3.11+ (no third-party dependencies). See `evidence/verification_log.md` for a real run with raw output.
