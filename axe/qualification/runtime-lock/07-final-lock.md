# P7 — Final AXE runtime optimization lock

**Decision: SOFTWARE CI QUALIFIED — ISOLATED CANDIDATE LOCKED.** 2026-12-16. This is an engineering acceptance record, not a release or deployment approval. The qualified candidate is the DOM-only materializer output (SHA-256 38c8a3d0997ee29b0addb51e20a126d17d83a7b67257ca6191473bf6c15ee1ac; git blob 3829da5e2fbc01fff2ad9432c51dc51e6a483682); its exact patch and source are frozen by lock.json. The baseline and candidate were independently rematerialized at final review and matched their original recorded identities. No production runtime, renderer, server, original acceptance harness, master/Love Portal or axe-engine branch changed. No new render, merge or deployment.

## Seven engineering priorities
| Gate | Evidence | Verdict |
| --- | --- | --- |
| P1 | c60100b8bf6d98abce1d8a4c4ec2e23ce1b35bfb | PASS |
| P2 | e05a195d0c3392c68086ec9c90fe824109a94478 | PASS |
| P3 | 9125962a4c86ee0bde2584293fce3dd884a7fed7; 54 deterministic checks; browser checks confirmed in P5/P6 | PASS |
| P4 | 46428ea778448336496b9d81839c1442b4f2d111; exact isolated materialization | PASS |
| P5 | run 48349298057; d0f3789cf597b4de49e97ddee10e56e2486a32b1; evidence 08e5638e38dd0739ec77046775b0f9c33f5a3f6f | PASS |
| P6 | run 48444166535; 0461aef7d7973aa0e762046d24b20af4ee0b7994; raw archives and 06-stability-result.md | PASS |
| P7 | this commit; lock.json and verify_lock.py | LOCKED |

## Evidence and repeatability
Downloaded and independently hashed all four P5/P6 ZIPs against Actions metadata; preserved P5 archive git blobs already match byte-identical downloads, P6 archive git blobs recorded in tree. Ran verify_lock.py locally over the four actual archives, checking raw per-trial counts, candidate identity, film hash reconciliation, functional outcomes, individual edge drops, latency and stability resource comparisons and teardown states. Recovered both original ZIPs from committed bytes, verified both archive SHA-256 and all four MP4 SHA-256 via extract_originals; verified their git blobs. Materialized baseline and candidate into disposable paths and verified their exact hashes and frozen input checks.

P5: 24 candidate orientation measurements (12 critical edge), 24 matched baseline, 8 native controls; candidate 0/3264 dropped, baseline 18/3264, native 0/1088. Candidate worst p95 desktop 19 ms/mobile 17.1 ms; both runner gates passed. No performance threshold changed.

P6: 40 total cycles, 20 candidate and 20 baseline, including 4 warm-up cycles per pair of modes on each runner (two per mode; 32 measured cycles overall). All 20 candidate and 20 baseline cycles and teardown checks passed. Candidate peak retained heap growth 106484 bytes (A) and 99464 bytes (B), baseline 101784 and 98384 bytes; additional growth +4700/+1080 bytes, below predeclared 2 MiB allowance. Zero retained growth in nodes, documents and JS event listeners. Pagehide tests dispatched PageTransitionEvent to exercise actual handler, followed by browser close; no claim that a synthetic pagehide is a physical device test.

## Reproduction and rollback
From repository root, execute `python axe/qualification/runtime-lock/verify_lock.py` (normal Python, not -O). For exact artifact reconstruction use the locked materializer, not the production file: with runtime-lock directory on sys.path, call materialize(Path("axe"), new disposable path outside axe, "dom-coalesced"). Verify SHA-256 against lock.json; use check_frozen(Path("axe")) before/after. extract_originals verifies both preserved archives and all film hashes from originals/. For rollback discard the disposable site; recreate using mode "baseline" and verify baseline hash. No production rollback needed: the production runtime was never changed. Do not force-reset protected branches or promote the candidate as part of this lock.

## Boundaries
Software Chromium CI qualifies the exact tested candidate and internal 12fps films only. No physical hardware, real GPU performance, commercial artistic approval, original reference match, Full HD dual-orientation production, RC4, deployment, or merge is certified or authorized. Separate owner-directed validation required for these. If candidate, source, evidence, playback inputs or acceptance contract changes, the lock no longer qualifies the altered build; rerun the applicable gates.