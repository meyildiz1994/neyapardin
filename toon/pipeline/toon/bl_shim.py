"""Linux/cloud stand-in for `blender -b [file.blend] [--factory-startup] -P script.py -- args` using the pip `bpy` module.
python bl_shim.py <file.blend|-> <script.py> -- args..."""
import runpy, sys
import bpy
blend, script = sys.argv[1], sys.argv[2]
rest = sys.argv[sys.argv.index('--'):] if '--' in sys.argv else ['--']
if blend != '-':
    bpy.ops.wm.open_mainfile(filepath=blend)
else:
    bpy.ops.wm.read_factory_settings(use_empty=False)
sys.argv = ['blender', '-b', '-P', script] + rest
runpy.run_path(script, run_name='__main__')
