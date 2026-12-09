# Runtime optimization lock — Priority 1: Evidence consolidation
Date: 2026-12-09. Status: provisional; NOT QUALIFIED. Branch only; frozen runtime, renderer, harness and Love Portal unchanged. Ref verification at operation start: axe-art-qualification 618b764caf1c42a52cc11bc4e684a3a7ddfe11b6; axe-engine 3f43376b1ab2eb2f3f2a103cb431f6cc925fed3b; master b526ab079f8c8171d2c8e224ed5053d95e2f5fde. Verified frozen blobs: index 285da99ac3a889b8bdfc5305bc8fee9a46ebb947; cinematic_browser.py 844507c238889116a903c12d7b0bc813d3de6209; render-cinematic.py d46620958fe5439d66c3019127d17cde069b88d2.

## Exact original inputs preserved
The accompanying ZIPs are byte-for-byte copies downloaded from the original Actions artifacts; local SHA-256 and git hash-object results were verified before uploading. MP4 hashes were independently calculated and match each embedded film-evidence.json. No re-encoding. These are unapproved internal QA drafts (384x216 and 216x384, 12fps, 140 frames, duration 11.666667s).
| Input | Run | Artifact | SHA-256 |
| --- | --- | --- | --- |
| dry ZIP | 46930010745 | 15634228285 | 5de573f5c63ca16c95711b45d3f2d939c0aacfd49b7cde4ca193b4c5ec14036e |
| dry landscape | same | same | 7cf78b14478531245a4720cba52b09ff13f543eed0f1ec8019ac52b0c06306ec |
| dry portrait | same | same | 9abab9812fcb8bd7f3409566db49634890439132e8260736a54df28ddcad1ffa |
| edge ZIP | 46947520449 | 15644575061 | 218e7ce6ddde6e5646dee36cf2aee1be2161bcca3cb3ddaa9fd6fb8b83a2c42c |
| edge landscape | same | same | 880fef3c7640f35cdfc3e36fa01ae69741e1a635557f32f7ae3baf237f251a20 |
| edge portrait | same | same | 4a83ccd4c5750abec52f5f80d3d5b397c530fddb1a714bc73a3369c1b990125a |

## Diagnostics — run 47463353642 (2026-12-05)
Both runner jobs failed diagnostic step; 29/32 measurements recovered from actual logs. Diagnostic artifact metadata reverified 2026-12-09: A 15906858952 SHA256 f41b947e5c1b0af452fab6a0997be0237b633846c73434bd75c67415c660dc39; B 15907803789 SHA256 a0763b1b47899eeedbede2a9ebdb0c3e45d8e155f1d31667685083f1d3ae64d7. Archive digests are metadata, not independently computed. 
| Mode | Measured | Drops/frames | Failed trial records |
| --- | ---: | ---: | ---: |
| baseline | 8/8 | 9/1088 | 0 |
| frame-driven | 5/8 | 2/680 | 3 |
| DOM-coalesced | 8/8 | 6/1088 | 0 |
| compositor-probe | 8/8 | 9/1088 | 0 |

DOM reduced LayoutCount A/B 69.2%/70.5%, LayoutDuration 55.1%/59.5%, TaskDuration 34.2%/34.4%, progress writes 69.3%/70.6%. 7/8 trials met 1% (one 2/136 = 1.471%); p95 17.0–18.5 ms. Provisional only. Frame-driven p95 83.5–100.7 ms plus functional assertions: reject. Compositor shadow removal changes visual specification: reject.
## Gates
Select only isolated DOM coalescing, preserve timeline, original media, scroll/seek/pause, reduced motion, fallback and finale. Independent uninstrumented original paired protocol: 24 integrated orientation measurements, eight native controls, every one of 12 edge trials <=1%, zero functional failures, applicable p95 desktop <=25 ms/mobile <=50 ms, existing acceptance gates unchanged. Follow with extended lifecycle/memory checks. No production promotion, Full HD, RC4, deployment, merge, artistic lock, physical device certification or owner visual acceptance inferred from diagnostics. Evidence must identify actual commit, film hashes, raw counts, runner conclusions and artifact links.