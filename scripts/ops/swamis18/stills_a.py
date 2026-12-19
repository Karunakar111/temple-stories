import os, runpy, sys
os.environ.setdefault("VARIANT", "A")
os.environ.setdefault("W3D_STILLS", "1,60,120,180" if "a" == "d" else "1,80,160,240")
sys.argv = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "corridor.py")] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
