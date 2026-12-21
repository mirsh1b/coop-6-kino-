#!/bin/sh
# QA-only Linux launcher for real High on headless Mesa/llvmpipe. No game flags.
# P52_QA_CHROMIUM must name the actual executable; it must not be this script.
set -eu
: "${P52_QA_CHROMIUM:?Set P52_QA_CHROMIUM to a known Chromium headless-shell executable}"
[ -x "$P52_QA_CHROMIUM" ] || { printf '%s\n' 'Chromium executable not found' >&2; exit 64; }
[ "$P52_QA_CHROMIUM" != "$0" ] || exit 64
export EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=true
if [ -n "${P52_QA_MESA_CACHE:-}" ]; then export MESA_SHADER_CACHE_DIR="$P52_QA_MESA_CACHE"; fi
# Last flags take precedence over Chromium's default choice of SwiftShader.
exec "$P52_QA_CHROMIUM" "$@" --use-gl=angle --use-angle=gl-egl --ignore-gpu-blocklist
