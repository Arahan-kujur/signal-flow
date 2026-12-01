"""Figure 8: Expert 1's email showing his points 1 and 3, with names blurred."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SCALE = 2  # upscale so Word does not soften the small text further
GAP = 14

# Boxes in the 669 x 651 screenshot fig8_expert_raw.png
BLUR = [
    (4, 4, 36, 37),     # avatar letter
    (42, 3, 290, 21),   # his name and email address ("to me" starts at y 23)
    (55, 39, 97, 58),   # the student's name in "Hi ...,"
]
PARTS = [(0, 191), (272, 367)]  # header to the end of point 1; point 3


def blur(im, box):
    region = im.crop(box).filter(ImageFilter.GaussianBlur(7)).filter(ImageFilter.GaussianBlur(5))
    im.paste(region, box)


def main():
    im = Image.open(HERE / "fig8_expert_raw.png").convert("RGB")
    for box in BLUR:
        blur(im, box)
    parts = [im.crop((0, top, im.width, bottom)) for top, bottom in PARTS]
    parts = [p.resize((p.width * SCALE, p.height * SCALE), Image.LANCZOS) for p in parts]
    gap = GAP * SCALE
    width = parts[0].width
    sheet = Image.new("RGB", (width, sum(p.height for p in parts) + gap), "white")
    sheet.paste(parts[0], (0, 0))
    y = parts[0].height
    ImageDraw.Draw(sheet).line([(0, y + gap // 2), (width, y + gap // 2)], fill=(150, 150, 150), width=2)
    sheet.paste(parts[1], (0, y + gap))
    sheet.save(HERE / "report_expert_reply.png")
    print("saved", sheet.size)


if __name__ == "__main__":
    main()
