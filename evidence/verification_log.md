# Verification Log

All commands below were actually run; output is pasted verbatim (no edits). No fabricated or anticipated output appears in this log.

## Environment

- OS: Windows-10-10.0.19045-SP0 (Windows 10 Pro 22H2, 64-bit)
- Python: 3.13.14 (CPython, `python -c "import sys; print(sys.version.split()[0])"`)
- git: 2.55.0.windows.3
- Third-party dependencies: none (standard library only)

## Check 1 — Acceptance criteria mechanical verification

Command (run in repo root, 2026-12-05):

```bash
python verify/check_ac.py
```

Raw output:

```
[PASS] AC1a 段数=6
[PASS] AC1b 第1段时长合计=150s 在120-240区间
[PASS] AC1b 第2段时长合计=130s 在120-240区间
[PASS] AC1b 第3段时长合计=150s 在120-240区间
[PASS] AC1b 第4段时长合计=160s 在120-240区间
[PASS] AC1b 第5段时长合计=185s 在120-240区间
[PASS] AC1b 第6段时长合计=220s 在120-240区间
[PASS] AC2 第5段含大改+勾选通知岗位镜头
[PASS] AC3 第6段含逐条确认后入库镜头
[PASS] AC4a 知识条目=5
[PASS] AC4b SOP=1
[PASS] AC4c 离职交接文档草稿=1
[PASS] AC4d 脱敏扫描：无手机号/邮箱/真实企业名
[PASS] 承诺 第1段含〔放大〕≥1
[PASS] 承诺 第1段含〔停顿〕≥1
[PASS] 承诺 第2段含〔放大〕≥1
[PASS] 承诺 第2段含〔停顿〕≥1
[PASS] 承诺 第3段含〔放大〕≥1
[PASS] 承诺 第3段含〔停顿〕≥1
[PASS] 承诺 第4段含〔放大〕≥1
[PASS] 承诺 第4段含〔停顿〕≥1
[PASS] 承诺 第5段含〔放大〕≥1
[PASS] 承诺 第5段含〔停顿〕≥1
[PASS] 承诺 第6段含〔放大〕≥1
[PASS] 承诺 第6段含〔停顿〕≥1
[PASS] 表格六列表头逐字（镜头序号/画面/操作/旁白全文/字幕要点/时长秒数）
[PASS] 订单原词逐字对照全部命中

共 27 项断言，通过 27，失败 0
```

Exit code: `0` (checked with `echo $?` immediately after the run).

Note on run history: the first run of `check_ac.py` failed 1 of 27 assertions ("表格六列表头逐字"). Root cause was a bug in the checker's own header-matching regex (it matched across table rows and kept whitespace, so verbatim header comparison failed), not a defect in the documents. The checker was fixed to match each header line exactly, then re-run to the 27/27 pass shown above. Raw output of the first run, pasted verbatim:

```
[PASS] AC1a 段数=6
[PASS] AC1b 第1段时长合计=150s 在120-240区间
[PASS] AC1b 第2段时长合计=130s 在120-240区间
[PASS] AC1b 第3段时长合计=150s 在120-240区间
[PASS] AC1b 第4段时长合计=160s 在120-240区间
[PASS] AC1b 第5段时长合计=185s 在120-240区间
[PASS] AC1b 第6段时长合计=220s 在120-240区间
[PASS] AC2 第5段含大改+勾选通知岗位镜头
[PASS] AC3 第6段含逐条确认后入库镜头
[PASS] AC4a 知识条目=5
[PASS] AC4b SOP=1
[PASS] AC4c 离职交接文档草稿=1
[PASS] AC4d 脱敏扫描：无手机号/邮箱/真实企业名
[PASS] 承诺 第1段含〔放大〕≥1
[PASS] 承诺 第1段含〔停顿〕≥1
[PASS] 承诺 第2段含〔放大〕≥1
[PASS] 承诺 第2段含〔停顿〕≥1
[PASS] 承诺 第3段含〔放大〕≥1
[PASS] 承诺 第3段含〔停顿〕≥1
[PASS] 承诺 第4段含〔放大〕≥1
[PASS] 承诺 第4段含〔停顿〕≥1
[PASS] 承诺 第5段含〔放大〕≥1
[PASS] 承诺 第5段含〔停顿〕≥1
[PASS] 承诺 第6段含〔放大〕≥1
[PASS] 承诺 第6段含〔停顿〕≥1
[FAIL] 表格六列表头逐字（镜头序号/画面/操作/旁白全文/字幕要点/时长秒数）
[PASS] 订单原词逐字对照全部命中

共 27 项断言，通过 26，失败 1
```

## Check 2 — Acceptance criteria cross-reference

| Acceptance criterion | Where satisfied | How verified |
|---|---|---|
| 1. 共 6 段，每段时长列合计在 120–240 秒之间 | `docs/recording_scripts.md` 六段表格 + 时长汇总表 | `check_ac.py` AC1a/AC1b：解析每段「时长秒数」列逐段求和（150/130/150/160/185/220），并与文档声明的合计值比对 |
| 2. 第 5 段包含选择大改并勾选通知岗位的镜头 | 第 5 段镜头 5-5（改选大改、勾选招商主管/招商专员/会员服务主管），另有 5-6 边界镜头（大改零勾选被拦截） | `check_ac.py` AC2：在第 5 段表格行中匹配同时含「大改」「勾选」「岗位」的镜头 |
| 3. 第 6 段包含逐条确认后入库的镜头 | 第 6 段镜头 6-4/6-5/6-7（行级确认/退回，仅确认行入库） | `check_ac.py` AC3：匹配同时含「逐条确认」「入库」的镜头 |
| 4. 演示数据全部虚构 | `docs/demo_data.md`（5 条目 + 1 SOP + 1 交接草稿 + AI 题目） | `check_ac.py` AC4a–AC4d：计数断言 + 手机号/邮箱/真实企业名脱敏扫描，全部无命中 |

## Check 3 — Deliverable inventory

The repository contains exactly these tracked files; the delivery text cites the repository URL and commit SHA, and the tracked file list can be verified on the public repository at any time:

- `README.md` — contents and how to verify
- `docs/recording_scripts.md` — the six scripts (deliverable 1)
- `docs/demo_data.md` — fictional demo data (deliverable 2)
- `verify/check_ac.py` — mechanical checker
- `evidence/verification_log.md` — this log
- `.gitignore`
