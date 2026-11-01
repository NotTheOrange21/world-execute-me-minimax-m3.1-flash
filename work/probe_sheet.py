import subprocess, os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/mathsheet'
os.makedirs(D, exist_ok=True)
times = [28.6, 29.4, 30.4, 31.4, 32.4, 33.2, 33.9, 34.8, 36.2, 37.2, 37.9,
         38.3, 39.2, 40.4, 41.4, 42.3, 43.0, 43.5, 44.4, 45.4]
TW, TH = 384, 216
cols, rows = 4, 5
sheet = Image.new('RGB', (cols * TW, rows * TH), (8, 8, 10))
dr = ImageDraw.Draw(sheet)
for i, t in enumerate(times):
    p = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', p], check=True)
    im = Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS)
    x = (i % cols) * TW
    y = (i // cols) * TH
    sheet.paste(im, (x, y))
    dr.text((x + 6, y + 4), 't=%.1f' % t, fill=(255, 230, 120))
sheet.save(ROOT + '/work/mathsheet/sheet.png')
print('contact sheet written: %dx%d, %d frames' % (sheet.width, sheet.height, len(times)))
