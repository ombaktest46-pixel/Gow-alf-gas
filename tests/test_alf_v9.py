"""Host-only tests of ALF config wiring; not a device or Android build test."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUN = (ROOT/'tools/android/bionic/run-bionic.sh').read_text()
BLOCK = RUN.split('# ALF: only validated settings reach the shell or renderer.\n',1)[1].split('\ncd "$base"',1)[0]

class AlfV9(unittest.TestCase):
    def run_config(self, pin, mask, mip, fail=False):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path/'config').write_text(f'alf_pin_cores={pin}\nalf_cpu_mask={mask}\nalf_scene_mip={mip}\n')
            taskset = path/'taskset'
            taskset.write_text('#!/bin/sh\nprintf "TASKSET %s %s\\n" "$1" "$2"\nexit '+('1' if fail else '0')+'\n')
            taskset.chmod(0o755)
            script = 'set -eu\nsetting() { sed -n "s/^$1=//p" "$CONFIG" | tail -n 1; }\n'+BLOCK+'\nprintf "MIP=%s\\n" "$GOW3_ALF_SCENE_MIP"\n'
            env = dict(os.environ, CONFIG=str(path/'config'), PATH=str(path)+':'+os.environ['PATH'])
            return subprocess.check_output(['sh','-c',script], env=env, text=True)
    def test_custom_big_cores(self):
        out = self.run_config('1','f0','2')
        self.assertIn('TASKSET -p f0',out)
        self.assertIn('MIP=2',out)
    def test_auto(self):
        out=self.run_config('0','ff','0')
        self.assertNotIn('TASKSET',out)
        self.assertIn('MIP=0',out)
    def test_bad_masks(self):
        for mask in ('00','0','xyz','100','f0;echo unsafe'):
            self.assertNotIn('TASKSET',self.run_config('1',mask,'invalid'))
    def test_rejected_affinity_falls_back(self):
        self.assertIn('retaining Android scheduling',self.run_config('1','80','1',True))
    def test_ui_runtime_wiring(self):
        ui=(ROOT/'android-launcher/app/src/main/java/ro/cobrabm/fexdroid/SettingsDialog.java').read_text()
        for key in ('alf_pin_cores','alf_cpu_mask','alf_scene_mip'):
            self.assertIn('changed.put("'+key+'"',ui)
            self.assertIn('setting '+key,RUN)
        gpu=(ROOT/'gpu/shadps4/video_core/renderer_vulkan/vk_rasterizer.cpp').read_text()
        self.assertIn('std::getenv("GOW3_ALF_SCENE_MIP")',gpu)
        self.assertIn('sampler_lod_bias += alf_bias',gpu)
    def test_defaults(self):
        ini=(ROOT/'tools/android/config/gow3-default.ini').read_text()
        for line in ('render_resolution=540p','fps_limit=60','engine_fps=60','alf_pin_cores=0','alf_scene_mip=2','async_shaders=0'):
            self.assertIn(line,ini.splitlines())
if __name__ == '__main__': unittest.main()
