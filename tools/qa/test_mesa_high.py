"""QA launcher must keep arguments intact and never fake game parameters."""
import os, subprocess, tempfile, unittest
from pathlib import Path
class Launcher(unittest.TestCase):
 def test_only_gl_selection_and_argument_boundaries(self):
  with tempfile.TemporaryDirectory() as t:
   fake=Path(t)/'browser with spaces';fake.write_text('#!/bin/sh\nprintf "%s\\n" "$EGL_PLATFORM" "$LIBGL_ALWAYS_SOFTWARE" "$MESA_SHADER_CACHE_DIR" "$@"\n');fake.chmod(0o755)
   launcher=Path(__file__).with_name('mesa_high.sh');env=dict(os.environ,P52_QA_CHROMIUM=str(fake),P52_QA_MESA_CACHE=str(Path(t)/'cache here'));arg='--user-data-dir=/a b'
   got=subprocess.run(['sh',str(launcher),arg],env=env,text=True,check=True,capture_output=True).stdout.splitlines()
   self.assertEqual(got,['surfaceless','true',env['P52_QA_MESA_CACHE'],arg,'--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist'])
if __name__=='__main__':unittest.main()
