import os, runpy, sys
os.environ.setdefault("VARIANT", "D2")
sys.argv = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "corridor.py")] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
