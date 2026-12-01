# Root-cause evidence — 2026-12-01
Run 46604824717, source bc47677b1f291923f9e0faeae5b0b9502a881069. All six ZIP SHA256 matched GitHub digests, 168 listed file hashes matched, all 28 source markers matched, 56 PNGs decoded at 576x324 or 324x576, manifests at 8.5/8.7s. All images inspected in four matched contact sheets.
- 15466360150 dc7150f4f2cfe58173019b0ce2525989612f27a60e3d362cfce3941efae85bfd
- 15466300342 433a3444e64174d56355a560efba44a37382916f0188663355f59422d89c7350
- 15465737656 b28f9a73d6be3a1a0fc9fb9eedce1e532eab0504e12df40974c91a5f4462f8a9
- 15465666115 d3c9b464141517cdbbde2b7332a13df59c51b061dc937d1463e144b1b5dd9b00
- 15465233190 8b5d0fcc6e546a3eaa043fab2362150cb0701a4c1e9a7a5197b397e47c6b0710
- 15464973157 25e285c8cc4ca645fa635c28d0f9c1618875a4a482546db200149fd1f33c5fbe

Portrait 8.7s: bright concentric disk at upper left persists with each individual explicit light off, all explicit lights off, cap removed, glass/liquid removed, fog removed, water camera visibility off and water entirely removed. Only world-off removes disk, but also removes sky. At 8.5s disk outside visible field; landscape neither sample shows disk. Warm key and pearl bounce materially affect hero lighting; fog and water removal alter horizon/material contrast, not disk. World dependency established, HDR-specific hypothesis not yet proven. Source inspection reveals earlier camera-only world mix is overwritten by later world-output link, and final constant .985 mix leaves .015 HDR contribution on every ray. Next test: exclude HDR on camera and transmission paths while retaining original .985 mix for other rays, compare complete crossing. No artistic acceptance; runtime untouched.
