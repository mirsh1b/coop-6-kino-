# Visual production ledger

All game-side art is local; no CDN, third-party viewer or external URL is required at playback. The release must keep notices with the distributed software. Source photographs used for reference are not game assets.

| Component | Origin and exact version | Permission / changes |
|---|---|---|
| Offline WebGL renderer, glTF decoder, mesh / skeleton helpers | [Three.js](https://github.com/mrdoob/three.js/tree/r166), npm three@0.166.1, original archive SHA-256 `ce585bcc9ce8a33c82b98472cc4ec2e7dae9c6a0435e38eaf0d2874a8d09bd1f` | [MIT](https://github.com/mrdoob/three.js/blob/r166/LICENSE); full original notice in `assets/visual/vendor/three.LICENSE.txt`. Addon import specifiers rewritten to relative local filenames. |
| Figure topology, deformation targets and joint landmarks (production inputs) | [MakeHuman core assets](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data); base.obj SHA-256 `8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c` | [CC0 1.0; asset/source distinction](https://static.makehumancommunity.org/about/license.html). Only core graphics data used, no MakeHuman source code or community-catalog assets. Production exports include game-specific modeling, materials, accessories and performances. |

| Fitted character clothing/materials/eyes/hair | [MakeHuman system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html), archive SHA-256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107` | First-party CC0 core pack; per-asset disclosures checked before each export. Original rig setup, texture work and performances. |
| Outlined/rasterised Cyrillic type | [DejaVu Fonts project](https://dejavu-fonts.github.io/), DejaVu Sans Condensed Bold | [Bitstream Vera / DejaVu license](https://dejavu-fonts.github.io/License.html), included in `art/DejaVu-LICENSE.txt`. No redistributable source font embedded in GLB/PNG. |
| Geometry reduction (production tool only) | [meshoptimizer v0.22](https://github.com/zeux/meshoptimizer/tree/v0.22) | [MIT](https://github.com/zeux/meshoptimizer/blob/v0.22/LICENSE.md). Only the resulting project geometry ships; no third-party executable or decoder in the runtime. |


### Measured office surfaces
Poly Haven [Painted Plaster Wall](https://polyhaven.com/a/painted_plaster_wall) and
[Wood Table](https://polyhaven.com/a/wood_table), [CC0](https://polyhaven.com/license).
Exact file URLs and SHA-256 for the six colour, tangent-normal and roughness maps:
[office-surfaces.json](sources/office-surfaces.json). The original creators' source
pages credit individual contributors. The game uses embedded, locally graded variants of
the maps; no runtime connection or transfer of a material library is required.

### Civilian transit cutaways
Original full [Speedboat](https://tevy.dev/models/speedboat) and [Narrowbody Airliner](https://tevy.dev/models/narrowbody-airliner) meshes and embedded material maps: **tevy**, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The former was adapted into an unbranded civilian municipal launch with a boarding rest and dry luggage cover; the latter passes outside a depot and is not controllable. Project-original pier, depot, props, animation, lighting and two lenses per insert. No remote model or decoder is loaded by a player. Pinned downloads, original hashes and build details: [civil-transit.json](sources/civil-transit.json).

### Original civic courtyard and diegetic static still (chapter 3)
Courtyard architecture, papers, typography layouts, props and cast blocking are original procedural work. The oak and plaster maps reuse the already-noticed source maps above; certificate letterforms use DejaVu Sans (notice included).

Static photograph, 12 September 2019: **Presidential Administration of the Russian Federation, www.kremlin.ru**. [Official photograph](http://www.kremlin.ru/catalog/persons/409/events/61516/photos/60878), [original file and permanent attribution record](https://commons.wikimedia.org/wiki/File:Хабиб_Нурмагомедов._12.9.2019.jpg), distributed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Adaptations: a 4:3 crop, resize to 640×480, WebP conversion, metadata removed. The licensed still is displayed on an in-world screen during a fictional sequence; no endorsement or participation by the pictured person is implied. Source SHA-256: `6e47482e822da9343a73a882cf120cac174e036a8a3bacb719667684550468cf`. The unmodified source is not packaged. The packaged credits file (`licenses/visual.txt`) contains this attribution.

### Official static archive image, E10

The official portrait of Vladimir Putin, [Wikimedia Commons source file](https://commons.wikimedia.org/wiki/File:Vladimir_Putin_12018.jpg), is credited to the Presidential Press and Information Office of the Russian Federation / Kremlin.ru. [Official photo service](http://eng.kremlin.ru/accreditation/photo). [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The original JPEG file (2658×3112) has SHA-256 `7837fe27d5b6c08d7dd979bd9d037b009dd0ff6fb97d7ee45379ce4b7965b149`. Changes: resized without distortion, placed in a neutral mat, re-encoded as WebP with visible source, licence, and fictional-dialogue notice. This is a fixed licensed image, not an animated actor or endorsement. All in-game lines are fictional and are not represented as a quotation or archival recording by the picture's subject.


### E01: still image on the queue monitor
The stationary queue monitor in a fictional, nonviolent parody uses [Иван Золо.png](https://commons.wikimedia.org/wiki/File:Иван_Золо.png), credited to **Эрик Шоков**, from [the published source](https://www.youtube.com/watch?v=8tWNyw8Elkk) dated 19 April 2025, under [Creative Commons Attribution 3.0 Unported](https://creativecommons.org/licenses/by/3.0/). Changes: fitted without cropping into a neutral 640 × 402 display and encoded as WebP. The pictured person does not endorse the game; the fictional dialogue is not a quotation or archival recording. Original PNG SHA-256: `84ded081e8204f58dea36f629cd8e0930a0c7fec81e03be02806b21c909217c4`.
