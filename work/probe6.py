import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
RAMP = ' .:-=+*#%@'
os.makedirs(ROOT + '/work/fr', exist_ok=True)
for t in [29.6, 76.2, 159.5]:
    out = ROOT + '/work/fr/c_' + str(t).replace('.', '_') + '.png'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',OUT,'-frames:v','1',out], check=True)
    im = Image.open(out).convert('L')
    cr = im.crop((90, 230, 570, 420)).resize((72, 16), Image.BILINEAR)
    g = np.asarray(cr).astype(np.float32) / 255.0
    print('')
    print('#### t=' + str(t) + '  left-column crop')
    for row in g:
        print('  |' + ''.join(RAMP[min(9, int(v*9.999))] for v in row) + '|')