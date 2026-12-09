# Priority 3 — deterministic compatibility tests
Local execution on exact frozen runtime blob 285da99ac3a889b8bdfc5305bc8fee9a46ebb947 (git hash-object verified), Python 3.12.16 and Node v24.22.3:
```
AXE_DOM_COMPAT_PASS 54 checks
AXE_DOM_ANCHOR_PASS six exact anchors; altered input rejected
```
Tests extract the actual patched paint function and gate, use a deterministic clock and DOM stubs, verify continuous throttling/scroll calls, pause and paused seeks, backward/reset/final, chapter/finale transitions, reduced motion, explicit invalidation, source/fallback eligibility, hidden-state transition, clock reversal, project changes, accessible navigation semantics. The gate has no asynchronous tasks or listeners. Explicit invalidation is wired to mount, resize, quality/presentation and WebGL restoration by the exact anchors; true browser events, media fallback, lifecycle teardown and memory remain mandatory in subsequent browser and stability runs. Mocked unit results are not a browser compatibility or performance qualification.