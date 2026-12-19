# P9-V11.7 actual-render visual review — 2026-12-19
Decision: PARTIAL; integrated candidate retained, final artistic lock NOT accepted.
Run 50513508245, commit 4685b93c744c3218710932af4aa9fff475a26dfe.
Landscape artifact 17319987482; portrait artifact 17320575889.
Both strict jobs succeeded; both ZIP CRC and path safety, four exact PNG SHA-256,
dimensions, two shot times, 128 samples, official Blender 4.3.2 OIDN, scan/HDR
hashes and six study manifests verified. All four actual PNGs inspected at native
resolution and in matched full-frame and product-detail sheets against four V10
controls and 24 selected-study PNGs (six variants x four shots). Prior winning
study PNGs also matched their recorded hashes. See V11-07-integrated-render-evidence.json.

| Shot | Observations | Gate |
|---|---|---|
| Landscape 8.0s | V11.4 microtexture and V11.6 larger framing preserved; shell fully visible but top margin small; left dark fragment and right tapered fragment remain; clear shoulder line and light cap glints. Water looks better but contact shadow is heavy and lacks convincing displacement/foam. | Partial |
| Portrait 8.0s | Best overall hero still; golden foreground ripples, larger readable bottle, scanned ribs; visibly separate left/right shell remnants and floating presentation weaken luxury realism. | Partial |
| Landscape 11.5s | V11.1C coherent curved reflections, V11.2 lowered fill line and V11.6 scale survive; grey ceramic-like cap, broad dark rectangular headspace reflection, weak liquid distinction, sparse underwater depth. | Needs correction |
| Portrait 11.5s | Label sharp, thick glass edge highlights and collar preserved, but rectangular shoulder band especially obvious and pearl smooth/grey. Background lacks believable depth/caustic character. | Needs correction |

Retain V11.4 water and V11.6 framing as offline candidates. V11.1C improved
lustre over V10 but not natural pearl. The V11.2 broad band is visibly present
in the individual lower-fill study and the integrated render; visual comparison
suggests it is associated with changed headspace, not a proven root cause.
V11.3 reduced rather than eliminated shell protrusions. V11.5 subtle atmospheric
gradient persists but does not prove physically resolved caustics. No claim of
full-animation continuity or calibrated fluid optics.

Recommend V11.8 bounded optical diagnosis: isolate headspace reflection sources
and wet/dry interface while retaining the outer glass, compare matched stills;
inspect shell component visibility/pivot/scan alignment; refine cap only as needed.
Do not change canonical runtime, Love Portal, P7 lock, P8 evidence or production
gate. No P10, merge, or deployment. P8 physical-device qualification remains partial.
