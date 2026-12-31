"""Extract raw linear single-channel PBR data for importers without channel routing."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(sys.argv[1])
tex=Image.open(root/'Nivea_Body_ORM_4K.png')
assert tex.size==(4096,4096) and tex.mode=='RGB'
assert tex.getchannel('R').getextrema()==(255,255)
folder=root/'channels'
folder.mkdir(exist_ok=True)
for chan,name in [('G','Roughness'),('B','Metallic')]:
    data=tex.getchannel(chan).tobytes()
    path=folder/f'Nivea_Body_{name}_4K.png'
    Image.frombytes('L',tex.size,data).save(path,compress_level=6)
    assert Image.open(path).tobytes()==data
    print(path.name,'non-colour, byte identical to',chan)
