import sys
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
from rembg import remove, new_session
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
# head-and-shoulders crop, square, leaving out the glass and the person at the edge
box = (-25, 80, 365, 568)
crop = im.crop(box)
W, H = 640, 800
size = W
crop = crop.resize((W, H), Image.LANCZOS)
sess = new_session('u2net_human_seg')
mask = remove(crop, session=sess, only_mask=True).convert('L').filter(ImageFilter.GaussianBlur(2))
# background: soft studio-style gradient in the site's off-white, with a hint of the blurred original for depth
from PIL import ImageDraw
bg = Image.new('RGB', (W, H), (232, 233, 229))
grad = Image.new('L', (W, H))
d = ImageDraw.Draw(grad)
for y in range(H):
    d.line([(0, y), (W, y)], fill=int(255 * (0.15 + 0.85 * y / H)))
dark = Image.new('RGB', (W, H), (205, 208, 204))
bg = Image.composite(dark, bg, grad)
blur = crop.filter(ImageFilter.GaussianBlur(28))
bg = Image.blend(bg, blur, 0.0)
person = ImageEnhance.Contrast(crop).enhance(1.06)
person = ImageEnhance.Color(person).enhance(0.92)
person = ImageEnhance.Sharpness(person).enhance(1.3)
final = Image.composite(person, bg, mask)
# soften the lower edge (the original photo ends at the left shoulder)
fade = Image.new('L', (W, H), 255); fd = ImageDraw.Draw(fade)
start = int(H * 0.74)
for y in range(start, H):
    fd.line([(0, y), (W, y)], fill=int(255 * max(0.0, 1 - ((y - start) / (H - start)) ** 1.4)))
side = Image.new('L', (W, H), 255); sd = ImageDraw.Draw(side)
for x in range(0, 110):
    sd.line([(x, 0), (x, H)], fill=int(255 * (x / 110) ** 0.8))
from PIL import ImageChops
final = Image.composite(final, bg, ImageChops.multiply(fade, ImageChops.lighter(side, Image.new('L', (W, H), 0)).point(lambda v: v) if False else ImageChops.multiply(fade, Image.composite(side, Image.new('L', (W, H), 255), fade.point(lambda v: 255 - v)))))
final.save(out, quality=90)
# smaller web version
final.resize((480, 600), Image.LANCZOS).save(out.replace('.jpg', '-480.jpg'), quality=86, optimize=True, progressive=True)
print('done')
