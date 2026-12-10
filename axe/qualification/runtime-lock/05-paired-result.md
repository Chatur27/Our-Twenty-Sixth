# P5 — Independent paired qualification: PASS
Run 48349298057, commit d0f3789cf597b4de49e97ddee10e56e2486a32b1; both jobs A 148465050413 and B 148465049713 completed successfully. Downloaded both exact action archives; independently computed SHA256 A 47c6f04676883a6d534ac2dd195fb127200eaa59a4b59793098c183d176b08f7 and B 4f86cc69813314e2d2456df40d54d7dc9293e5be6265ce21ec3e0db56f1933af match GitHub metadata; ZIPs preserved adjacent to this report. Inspected paired.json from each; all runner gates true, 12 trial runs each, 24 orientation records each across baseline and candidate, each of the 8 native controls completed 136 counted frames and zero drops. Both candidate served SHA256 38c8a3d0997ee29b0addb51e20a126d17d83a7b67257ca6191473bf6c15ee1ac. All 4 film SHA256 match P1. P1 and P4 independently verified archive digests before commit; CI revision ran extract_originals for both files (checks ZIP digest before reading manifest, verifies film hashes), therefore original archive integrity enforced in both successful jobs. No expired downloads used.

| Runner | Runtime | Dry drops/frames | Edge drops/frames | Worst landscape p95 (ms) | Worst portrait p95 (ms) |
| --- | --- | --- | --- | --- | --- |
| A | baseline | 3/816 | 5/816 | 19 | 17.1 |
| A | DOM | 0/816 | 0/816 | 17.8 | 17 |
| B | baseline | 4/816 | 6/816 | 18.1 | 17.2 |
| B | DOM | 0/816 | 0/816 | 19 | 17.1 |

Candidate 24/24 complete, edge 12/12 at <=1%, 0/3264 drops across all measurements, baseline 18/3264; native 8/8 complete, 0/1088. All measured candidate latency gates passed; no functional failure. These are software CI measurements of internal 12fps QA films, not a physical device or artistic release certification. P6 extended stability and cleanup and P7 final lock still mandatory. Protected branches and source blobs independently reconfirmed after P5.