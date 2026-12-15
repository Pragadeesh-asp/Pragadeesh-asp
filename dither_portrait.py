"""1-bit Floyd-Steinberg portrait from the cutout, as a base64 PNG (bone-white dots, transparent background)."""
import base64, io
from PIL import Image, ImageOps, ImageEnhance, ImageFilter


def dithered(w=270, crop=(260, 190, 1420, 1450), ink=(232, 230, 225)):
    src = Image.open("source/portrait-cutout.webp").convert("RGBA").crop(crop)
    h = round(w * src.height / src.width)
    src = src.resize((w, h), Image.LANCZOS)
    a = src.getchannel("A")
    g = ImageOps.grayscale(src.convert("RGB"))
    g = ImageOps.autocontrast(g, cutoff=(2, 1), mask=a.point(lambda v: 255 if v > 128 else 0))
    g = ImageEnhance.Brightness(g).enhance(1.12)
    g = g.filter(ImageFilter.UnsharpMask(1.2, 140, 1))
    g = Image.composite(g, Image.new("L", g.size, 0), a.point(lambda v: 255 if v > 110 else 0))
    bw = g.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
    out = Image.new("RGBA", g.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", g.size, ink + (255,)), mask=bw)
    buf = io.BytesIO(); out.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode(), g.size


if __name__ == "__main__":
    import sys
    b64, size = dithered()
    open(sys.argv[1], "wb").write(base64.b64decode(b64)); print(size, len(b64) // 1024, "KB b64")
