import os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for name, t in [('m82.png', 82.0), ('m86.png', 86.0)]:
    a = np.asarray(Image.open(ROOT + '/work/' + name).convert('L')).astype(np.float32)
    # the read-out panels sit at the left and right thirds; look for bright text
    left = a[200:700, 60:560]
    right = a[200:700, 1360:1860]
    print('%s  t=%.1f   the left panel max %3.0f (bright text pixels %5d)   the right panel max %3.0f (%5d)' %
          (name, t, left.max(), int((left > 170).sum()), right.max(), int((right > 170).sum())))
