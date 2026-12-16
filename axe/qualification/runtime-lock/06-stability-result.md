# P6 — Extended stability result: PASS
Both jobs A 148803310381 and B 148803310110 of run 48444166535 completed successfully on 0461aef7d7973aa0e762046d24b20af4ee0b7994. Independently downloaded the archives and rehashed bytes: A 42d8bbfce8199c4a03fefcf9547bfc72dd6b6645c3296626808b80835edfe43e; B 216827896e178ae3c0b691aea077c5484b039771939afc8e8c9fd2d902617a8e; match Actions metadata. Verified both original ZIP digests plus all 4 film hashes, candidate identity, functional cycles, video-listener consistency, frame/listener cleanup and all retained-resource gates from raw stability.json in each archive.

| Runner | Baseline cycles | Candidate cycles | Baseline peak heap growth | Candidate peak heap growth | Additional heap |
| --- | --- | --- | --- | --- | --- |
| A | 10/10 | 10/10 | 101784 B | 106484 B | +4700 B |
| B | 10/10 | 10/10 | 98384 B | 99464 B | +1080 B |

Every mode/runner: 2 warmups + 8 measured cycles; 9 retained samples (post-warmup baseline plus 8 repetitions). All functional checks, missing media, persisted/non-persisted pagehide and cleanup passed, candidate and baseline zero growth in retained nodes, documents or JS listener counts. Actual video listeners removed at teardown. Heap sampling is software Chromium CDP after GC only; not a process RSS, GPU memory or physical-device certificate. P6 raw archives preserved byte-for-byte.