# SDD ledger — plan: docs/superpowers/plans/2026-12-15-jfet-web.md

- Root cause: no src/web.py and no listener on TCP 8000; user reached URL before implementation, not a firewall failure.
- Execution: continue the user-requested Python-backed web feature in this session to resolve the reported inaccessible page.
- Ruling: Retain the user's current in-place/uncommitted workflow and Markdown ledger rather than POSIX scripts requiring committed BASE; cost: no commit-range isolation or GitHub SHA until submission.
- Pre-flight: Task 1 returns transfer/curve/self_bias JSON consumed by Task 2; fields match unchanged Python APIs. Task 3 documents the same command and loopback URL. No interface conflicts.
- [x] Task 1: Python API and local server — missing module RED → all 34 tests GREEN; loopback server, JSON adapter and HTTP protections verified.
- [x] Task 2: Thai UI and browser verification — asset 404 RED → 35-test suite GREEN. Actual browser verified J4/J5, stale values hidden, IDSS change, invalid input, scientific notation, extreme VP, simulated fetch failure and recovery. Desktop screenshot inspected; mobile 390x844 computed correctly with no horizontal overflow. Mobile screenshot save denied by tool path policy; not retried.
- Test fixture correction: GET and deliberately negative Content-Length requests now send no body; the old helper attached a POST body and caused intermittent Windows connection resets while early-rejected data remained unread.
- [x] Task 3: Documentation and final verification/review — README startup/shutdown/connection-refused instructions added; web validation separated from CLI evidence. Fresh-context reviewer completed.
- Final: fixed rejected POST connection resets on Windows — test_rejected_post_bodies_always_return_readable_json RED (4 transport errors) → GREEN (25 repetitions each for 413/415/403); complete suite 36/36. The handler now flushes response, half-closes its write side and discards pending input within 64 KiB/250 ms bounds before closing. Restarted only the server process launched by this session to load the fix.
- Final: minor (deferred): Extremely deeply nested JSON below the size limit can raise RecursionError and disconnect that request; server remains available, normal UI cannot generate such payloads.
- Final: Ruling: Verify full suite and original CLI ourselves rather than treat reviewer's limited rerun as complete evidence; cost: no formal proof beyond covered cases.
- Final: Ruling: Keep physics unchanged and use existing numerical tests/reference checks; cost: no additional validation of physical model assumptions beyond the lab's ideal model.
- Final: Ruling: Keep scope loopback-only teaching app, no production/LAN deployment or comprehensive accessibility certification; cost: not suitable for public hosting without further hardening/audit.
