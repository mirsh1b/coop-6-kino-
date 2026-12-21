# Linux: qualification of genuine two-seat High on software Mesa

This standalone QA launcher changes only which native graphics backend Chromium uses. It does not reduce dimensions, change shadows, inject clocks or acknowledgments, change browser traffic, or change the Windows game launch. Linux host needs Chromium/ANGLE, surfaceless EGL and Mesa llvmpipe. No GPU is claimed. Fail closed if WebGL2 won't initialize; inspect the renderer and full-size buffers before counting a run.

    export P52_QA_CHROMIUM=/absolute/path/to/chrome-headless-shell
    export PLAYWRIGHT_BROWSERS_PATH=/absolute/path/to/playwright-browsers
    export P52_QA_MESA_CACHE=/absolute/path/to/writable/mesa-cache  # optional
    python3 tools/qa/checkpoint_pair.py --root "$PWD" --browser "$PWD/tools/qa/mesa_high.sh" --scene E10.S08 --recipe a --output /absolute/path/to/unused-output --width 1280 --height 720 --budget-seconds 240 --capture --native-diagnostics
    python3 tools/qa/mux_capture.py /absolute/path/to/unused-output

Measure speed with the paired host clock AND actual inter-frame intervals for each seat. Real elapsed time reaching the last card does not prove fluid animation or audiovisual sync. The original software drivers differ markedly even with the same game content, browser, pixel sizes, and audio capture. Optional parallel pairs require separate hosts, profile/save folders and local mix captures. Do not silently drop either seat to increase speed. Preserve the two original captures even after alignment.
