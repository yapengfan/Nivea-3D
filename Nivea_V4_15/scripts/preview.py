from pathlib import Path
import sys,bpy,importlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from pictures import grab
args=sys.argv[sys.argv.index('--')+1:]
for script in args[0].split(','):
    importlib.import_module(script).apply()
for label in args[2:]:grab(label,True,args[1])
