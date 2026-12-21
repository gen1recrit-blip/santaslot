import sys
from PIL import Image
# sheet.py out.jpg cols tilew crop(x0,y0,x1,y1|-) files...
out, cols, tw, crop = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fs = sys.argv[5:]
ims = []
for f in fs:
    im = Image.open(f).convert('RGB')
    if crop != '-': im = im.crop(tuple(int(v) for v in crop.split(',')))
    r = tw / im.width; ims.append(im.resize((tw, int(im.height * r))))
th = ims[0].height; rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20))
for i, im in enumerate(ims): s.paste(im, ((i % cols) * tw, (i // cols) * th))
s.save(out, quality=82)
