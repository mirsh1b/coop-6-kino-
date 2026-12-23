# E07.S01 — short paired review scope (not an acceptance)
Base: b1f6f0b. Candidate room/hand: 7ba289e. This document and the
projection regression cover the live room's presence rule and review plan.
No film clock is advanced and no final approval is recorded by the test.

| Elapsed | Camera/source | What must be distinct and checked in motion |
| --- | --- | --- |
| 0–10.6 s | E01.S01.P05 archive | Opening A/B/C/D; historical cast, kit and sound; not the classroom. |
| 10.6–13.6 s | E01.S01.P06 or P07 archive | Own camera and recording for each of the four openings. |
| 13.6–15.0 s | E07.S01.P30–P33 | Live projector reaction. Own previous photograph in projector, correct present-day people; hand moves in the beam, no hard streaks across faces or prior voice attributed to a current mouth. |
| 15.0–26.0 s | E07.S01.P15/P16 | Separate cameras. Reached archive plate stays on the screen. Three distinct casts: all present, first absent, second absent. Sightline, desk contact, lighting, window depth, start seam and corridor handoff. |
| 26.0–42.0 s | E07.S01.P17/P18 | Three casts; check each role's own garage dressing, stationary finish, clock, non-overlapping sound and actual transition to the role-local choice card. |

Local legal matrix: `python3 -m unittest tests.integration.test_e07_classroom_matrix`.
The authored route A is varied only through allowed answers to E01.C01,
E06.C03 and E06.C04. Checked: 4 openings × 3 cast states × 3 signature
eligibilities × 2 cuts × 2 seats = 144 projections. Cut and authorization
must not add an extra body, leak the other insert, or change the film.
Archive IDs are real prior tickets; tests do not persist a whole campaign.

Minimal non-duplicated paired *film intervals* for this matrix: 4 × 13.6 s
archival opening; 12 × 12.4 s combined projector/classroom (image and present
cast both matter); 3 × 16 s garage = 251.2 s, **plus** overlap on edits,
load, card interaction and a reviewer. Equivalently 12 ordinary paired
42 s scenes cover the cross-product without skipping or splicing.
Check the returned radio starts at sample offset 5.6 s after the classroom
speech, at global 28.095 s. Legacy saves lacking the radio-edit flag are
a different compatibility case and are not included in the 72 legal prefixes.
Screen and audio checks require both actual private clients. Matching checksums,
zero JS errors, isolated renderer frames and this matrix are not A/V approval.

Late garage (P17/P18): patched surfaces remain the existing authorised local
room. The flat base slab was coplanar with the paving; it now sits 8 mm
below all 50 measured tiles/points. The two cameras see concrete, plaster
and painted surfaces in 55–115 and 83–139 of 216 grid cells, respectively,
across nine samples per role (scenery only; actors can occlude). Two
separate roughness/normal families prevent sealed concrete and wall plaster
from reading as one material. Source of plaster: existing, attributed CC0
asset in `art/sources/office-surfaces.json`; concrete authored locally.
`node tools/art_units/test_e07_garage_surfaces.mjs .` is a bounded physical
test, not a paired renderer or visual acceptance.
