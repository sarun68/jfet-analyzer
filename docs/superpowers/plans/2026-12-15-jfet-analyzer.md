# JFET Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** สร้าง Python CLI สำหรับ Transfer Curve และ Self-Bias พร้อมผลตรวจสอบที่รันจริง

**Architecture:** แยก pure transfer model, solver, plotting และ CLI ตามแบบที่อนุมัติ พัฒนา Transfer แบบ end-to-end ก่อนเพิ่ม solver และผล validation

**Tech Stack:** Python 3.10+, standard library unittest/argparse/math, matplotlib

**Spec:** `docs/design.md`

## Global Constraints

- หน่วยทั้งระบบ: mA, kΩ, V
- N-channel JFET เท่านั้น, Gate grounded และ IG ประมาณศูนย์
- ไม่ทำ AC, Web UI, SPICE หรือโมเดล Ohmic
- ใช้ Python standard library และ matplotlib สำหรับกราฟเท่านั้น
- CLI exit codes: 0 = success, 1 = model warning, 2 = input/operational error
- ห้ามอ้าง candidate นอก Saturation เป็น Q-point จริง
- ไม่ commit/push หรือส่ง Moodle จนกว่าผู้ใช้จะสั่ง
- แยกผลรันของ AI ออกจากการตรวจด้วยตัวเองของนักศึกษา

## Review Focus

- ค่าที่ถูก parse ได้แต่เป็น NaN/Infinity ต้องถูกปฏิเสธ (Task 1/3)
- จำนวนจุดเป็น 1 หรือเกิน 10001 ต้อง error ไม่สร้างกราฟ (Task 2)
- RS=0 ต้องคำนวณได้โดยไม่หารศูนย์ (Task 3)
- ค่ามากจน overflow หรือ solver ไม่ลู่เข้าต้องไม่แสดง success (Task 1/3)
- path เขียนไม่ได้ต้องมี error อ่านรู้เรื่องและ exit 2 (Task 2)

## File Map

- `src/__init__.py`: package marker
- `src/jfet_model.py`: validation, transfer, curve sampling
- `src/plotting.py`: non-GUI PNG rendering
- `src/self_bias.py`: physical-root solver and operating-model status
- `src/cli.py`: command parsing and presentation
- `tests/test_model.py`, `tests/test_cli.py`, `tests/test_plotting.py`, `tests/test_self_bias.py`: unittest
- `requirements.txt`, `.gitignore`, `README.md`: dependency, generated cache exclusions, installation/run guide
- `docs/validation.md`, `outputs/*.png`: real evidence

### Task 1: Transfer model — complete

**Files:** Create `src/__init__.py`, `src/jfet_model.py`, `tests/test_model.py`, `.gitignore`.

**Interfaces:**
- `validate_device(idss_ma: float, vp_v: float) -> None`: raises ValueError on invalid input
- `transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float`
- `curve_samples(idss_ma: float, vp_v: float, points: int = 201) -> tuple[list[float], list[float]]`

- [ ] Write tests: `test_j1_j3` asserts 8, 0, 2 mA for VGS 0, -4, -2 with IDSS=8/VP=-4; VGS=-5 gives 0. `test_invalid` rejects IDSS<=0, VP>=0, VGS>0 and non-finite parameters. `test_samples` asserts 201 points, endpoints (-4,0)/(0,8), monotonic current, rejects noninteger and counts outside 2–10001. `test_overflow` checks unrepresentable arithmetic raises ValueError rather than returning NaN/Infinity.
- [ ] Run `python -m unittest discover -s tests -p test_model.py -v`; expect failure due to missing module.
- [ ] Implement model using math.isfinite and explicit units; use loop for curve samples, include exact endpoints, reject numerical failures with ValueError.
- [ ] Repeat command; require all tests PASS. No commit (user has not requested one).

### Task 2: Transfer CLI and PNG — complete

**Files:** Create `src/plotting.py`, `src/cli.py`, `tests/test_plotting.py`, `tests/test_cli.py`, `requirements.txt`; update `.gitignore` if needed.

**Interfaces:**
- Consumes Task 1 model functions.
- `save_transfer_plot(vgs_values: list[float], id_values: list[float], output: str) -> None`
- `main(argv: list[str] | None = None) -> int` in CLI; module entry calls sys.exit(main()).

- [ ] Write failing tests: plotting writes PNG signature into TemporaryDirectory, creates parents, labels axes VGS (V) and ID (mA), includes saturation-model title, handles output path that is a directory. CLI subprocess with `transfer --idss-ma 8 --vp-v -4 --vgs-v -2` prints ID 2.000000 mA and exits 0; invalid VP exits 2; `--points 1/10002` exits 2; unwritable/directory path exits 2 without traceback. Default graph path is outputs/transfer_curve.png; explicit output and VGS can be used together.
- [ ] Run `python -m unittest discover -s tests -v`; expect new tests FAIL before implementation.
- [ ] Check Python/matplotlib availability, install requirements only if necessary. Implement argparse transfer command with spec options, output default behavior and error handling. Use matplotlib Agg backend, close figures after save. Requirements contains matplotlib as only external package.
- [ ] Run all tests. Run transfer commands with IDSS=8 and 10, VP=-4 into `outputs/transfer_curve.png` and `outputs/transfer_curve_10ma.png`. Inspect actual generated plots for labels and changing endpoints before claiming success.

### Task 3: Self-Bias solver and CLI — complete

**Files:** Create `src/self_bias.py`, `tests/test_self_bias.py`; modify `src/cli.py`, `tests/test_cli.py`.

**Interfaces:**
- Consumes `transfer_current` and `validate_device` from Task 1.
- `solve_self_bias(idss_ma: float, vp_v: float, vdd_v: float, rd_kohm: float, rs_kohm: float) -> dict[str, float | bool | str | None]`
- Keys: id_ma, vgs_v, vds_v, saturation_threshold_v, model_applicable, status, warning.

- [ ] Write failing tests: J4 returns (2,-2,9), model_applicable True; J5 returns candidate (2,-2,0), False and warning; absolute error <=1e-6. RS=0 J8 returns (8,0,7). RD=0 is accepted. VDD<=0, negative R, nonfinite inputs raise ValueError. Overflow or nonconvergence does not return success. Saturation equality passes and just-below boundary fails (use RS=0 to avoid root-rounding ambiguity). CLI J4 exit 0, J5 exit 1 and Candidate/NOT a verified Q-point text, J6 exit 2. Invalid transfer still works as before.
- [ ] Run all tests; require new solver/CLI tests FAIL for expected missing functionality.
- [ ] Implement bisection bracket [0,min(IDSS,-VP/RS)] for RS>0, tolerance 1e-10 mA and max 256 iterations, residual <=1e-9*max(1,IDSS); handle midpoint stagnation with residual check. RS=0 separate. Validate all numeric outputs finite. Compare unrounded VDS >= VGS - VP without optimistic tolerance. Add self-bias CLI flags per spec and clear candidate wording for warning.
- [ ] Run all tests; run actual J4 and J5 CLI commands from spec, capture stdout/stderr and exit code. No commit.

### Task 4: Evidence and user documentation — complete

**Files:** Create `README.md`, `docs/validation.md`; update `docs/ideas.md` checklist and this plan checkboxes only for actually completed steps.

**Interfaces:** Consumes working CLI and actual generated PNG files from Tasks 2–3.

- [ ] Run complete unittest suite and J1–J9 commands. Include NaN input, invalid VP and VGS, J2 cutoff, RS=0 and changed IDSS plot. Record actual observed results and nonzero codes without treating expected warnings/errors as test failures.
- [ ] Write validation Input → Expected → Observed → PASS/FAIL from actual outputs, include manual-reference algebra J3 and J4 and rejection of 8 mA root. Label these as AI-executed checks, leave student's own verification and rationale clearly pending, not fabricated.
- [ ] Write README in Thai with Python requirement, pip install, exact commands matching implemented CLI, units, actual output samples, warning meaning, model limits, tests command, artifact paths and submission checklist. Leave GitHub URL/SHA as pending, not invented.
- [ ] Verify `python -m unittest discover -s tests -v`, `python -m compileall src`, run documented commands, inspect graphs and `git status --short`. Review changes against design. Report actual results, remaining student checks and no push performed.

## Plan Self-Review

- FR-01/02 and graph: Tasks 1–2; FR-03/04: Task 3; FR-05: Tasks 1–3.
- NFR units, modularity, precision, Windows and dependency limits: Tasks 1–4.
- J1–J9 and Review Focus mapped into test steps above.
- Interfaces and dictionary keys match spec; no new features or unauthorized commits.

## Execution Status

User approved Native execution. All four tasks completed; execution details, RED/GREEN evidence, review findings and rulings are in `2026-12-15-progress.md`. Step checklists above preserve the original plan; the ledger is the authoritative execution record. Final suite: 26 passing tests. Student checks and GitHub submission remain pending.
