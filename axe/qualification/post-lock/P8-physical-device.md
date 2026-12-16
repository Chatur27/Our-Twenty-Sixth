# P8 — physical-device performance pilot (started; not qualified)

P7 remains SOFTWARE_CI_QUALIFIED_LOCKED at 936eeef39a2893f626ef807c71cf76445849d492.
No source, renderer, media archive, P7 gate, or release approval is changed.

## Desktop pilot

Run in a byte-exact checkout of axe-art-qualification (disable Git CRLF conversion
when cloning on Windows; do not change frozen files). Python 3.11+, Node, Playwright
and installed Microsoft Edge or Google Chrome are required. Example from repo root:

    python -m pip install playwright
    python axe/qualification/post-lock/physical_probe.py --browser msedge --device-label "Intel UHD 620 Windows laptop" --output ../AXE-P8-desktop

Use a normal, hardware-accelerated browser on AC power, close heavy background apps,
keep the headed window foreground/unobscured, and do not interact during the test.
Record GPU driver, browser version, display refresh rate, power mode and device
model (no serial numbers). The script records GPU/CDP evidence and raw reports.
Three rounds per mode and film, both viewports: 24 playback measurements, 12
candidate/12 baseline. Original media and served runtime hashes verified before
launch; both modes run in fresh isolated sites. Baseline is a comparison, not
a candidate performance gate. Functional/browser/WebGL and credible hardware
renderer evidence required for both. Candidate p95 <=25 ms landscape and <=50 ms
portrait; every edge trial <=1% drops. All candidate trials must complete.
Return the entire evidence directory including failed reports; don't cherry-pick.
A headed browser and software renderer detection are not proof of a physical
machine; user attestation of the host remains mandatory. The portrait viewport
is not a physical phone. This pilot does not rerun the entire P6 resource soak.

## Actual mobile gate (pending)

Select at least one physical Android Chrome device and, if available/targeted,
an iPhone Safari device. Record device model/OS/browser/refresh rate/power mode.
Use an isolated copy of the same locked candidate and original hashed media;
bind only loopback. On Android, USB debugging + adb reverse can forward a local
test server without LAN/public deployment; exact mobile measurement harness and
Safari-compatible instrumentation still need to be established. No mobile
emulator may substitute for an actual handset. Capture repeated portrait and
landscape full playback for both source roles, verified playback quality
counters, p95 cadence, seek/replay/orientation/fallback, plus thermal and battery
observations; repeat the 3-round candidate gate. Do not infer Safari support or
a physical-device pass from desktop Chrome. If required counters unavailable,
mark that gate unverified rather than passed. Device/operator reviews pending.

## Evidence

p8-preflight.json records successful byte-exact materialization, original media
verification and compilation of the derived desktop harness in the cloud
environment. It contains no hardware measurements or qualification claim.
Do not merge, deploy or initiate Full HD production based on this pilot.
