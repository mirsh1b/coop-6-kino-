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
