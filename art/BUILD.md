# Rebuilding the featured performers

Production dependencies: Blender 4.3.2, Python 3.11+ with Pillow. The pinned MPFB authoring extension stays in a disposable build cache; the players never install it, and its code is not redistributed. The source layer is mixed from first-party CC0 targets, skinned by the bundled skeleton and dressed before export. Runtime facial channels are jaw opening, lip round, individual left and right closure, and brow tension.

From the project directory on Linux or macOS, with a scratch path outside the checkout:

    export PATROL_ART_CACHE=/tmp/patrol52-asset-cache
    export PATROL_ART_OUTPUT="$PWD/assets/visual"
    export BLENDER_USER_RESOURCES="$PATROL_ART_CACHE/blender"
    python3 tools/art/prepare_art.py
    for a in actor01 actor02 actor03; do
      blender -b --factory-startup --python-exit-code 1 --python tools/art/build_actor.py -- "$a" || exit 1
    done

All external inputs are hash-pinned by the preparation script. For each applied skin, hair, eye, boot and uniform template it requires the original license disclosure. The system pack is [MakeHuman's CC0-only core asset pack](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html), not an AI model or community catalog of unclear ownership. art/SOURCES.md records the licenses. The client uses only local, fitted outputs. Raw source, tools, authoring dependencies and this document are not release assets.

## Locations and diagnostic crew

Static and moving pieces are authored in metres; the set exporter batches immobile pieces while retaining named door, cover, collar and prop origins. Rebuild the three current locations with `blender -b --factory-startup --python-exit-code 1 --python tools/art/build_set.py -- set01` (also set02, set03). The fourth, different adult performer uses `build_actor.py -- actor04` with the same cache and output.

DejaVu Sans Condensed Bold is used for outlined set signage and rasterised private props. Its source font is not distributed as an installable font. The visual ledger includes its notice.

## Low-compute render geometry

Hardware clients keep the full GLBs. For software rasterizers the separately granted LOD file is an ordinary local GLB. The cloth and body are simplified using the same surviving-vertex map for positions, UVs, weights and all five facial shapes. Static architecture is prelit and batched, whereas active objects retain their separate origins and shapes.

The production-only simplifier is meshoptimizer 0.22, official archive `https://codeload.github.com/zeux/meshoptimizer/tar.gz/refs/tags/v0.22`, SHA-256 `e296cf0685b6421f84bd8a44d0a3cca82a219500f11c793dfbb6087ec86bb1a3`. Verify this digest before extracting. Point `MESHOPT_SIMPLIFIER` at its `js/meshopt_simplifier.js`, then run `node tools/art/build_lods.mjs assets/visual/actor*.glb assets/visual/set*.glb`; `python3 tools/art/test_lods.py -v` checks the resulting files. The simplifier and its WASM do not ship to players.


## Office material and optical pass
After prepare_art.py run tools/art/film_textures.py with the same PATROL_ART_CACHE.
PATROL_PBR_SOURCE can point to the six pinned offline originals listed in
art/sources/office-surfaces.json (otherwise the production script fetches and verifies each).
It prepares tiled, metric plaster and lightly finished veneer, separately graded albedo,
microrelief and specular roughness for both original leads; Blender packs everything into
the GLBs. These steps need NumPy/SciPy/Pillow on the production workstation, not in the game.
The four eye morphs rotate around separate anatomical centres rather than sliding a texture.

## E04: continuous rain street and pharmacy

`tools/art/e04_world.py` authors the night street, the two distinct waiting places, the real shop interior, the opening door, two chairs, a folding umbrella and separate handhelds in metres. From the project root run:

    blender -b --factory-startup --threads 2 --python-exit-code 1 --python tools/art/e04_world.py -- full
    blender -b --factory-startup --threads 2 --python-exit-code 1 --python tools/art/e04_world.py -- lite
    python tools/art/test_e04_set.py -v

These are independent fully embedded exports of the same physical set, not photographs or game-ready animations on their own. The original, fitted car from our set04 is extracted within its local dimensions and transformed to the measured driver mark. The two distant architecture modules and their original embedded textures are taken from the already licensed set02 storefront and apartment in [scene-modules.json](sources/scene-modules.json); no new third-party materials or downloads are required. The shop door pivots at (-4.64, 3.54, 0), with a physical open wall beyond it. Items intended to exist only in the current shot start hidden and become visible only when the current granted clip animates them. Ordinary set furniture remains in place. The test only checks geometry, bind points and named morphs; it cannot judge the footage.

### Wardrobe joint mount

A ticketed shot may use `prop.worn={actor,bone,offset?,rotation?}`. The only joints are `lowerarm_r` and `upperarm_l`, and the wearer must be in the same clip. The origin is the animated glTF joint pivot. Offset is XYZ in that joint's own basis, in physical metres (up to 0.45 per axis, independent of body scale). Rotation is intrinsic XYZ in degrees (±180), applied after the current bone orientation, before the prop's authored rest orientation. Author the garment opening at its own origin; when both arrays are zero it seats exactly at the joint. Never specify a world transform, a held object or a handover on the same item. Visibility is false if the wearer is absent/hidden or the item's own visibility track is off. This is a cinematic wardrobe attachment, not an inventory or interaction.
