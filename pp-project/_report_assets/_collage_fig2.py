"""Figure 2: three screens of the fitness app design project, layered like cards."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).parent
W, H = 1500, 900  # 5:3, the shape of the figure's space in the report
GREEN = (40, 189, 140)
SS = 4  # supersampling for smooth rounded edges


def rounded_mask(size, radius, inset=0):
    w, h = size
    big = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(big).rounded_rectangle(
        [inset * SS, inset * SS, (w - inset) * SS - 1, (h - inset) * SS - 1], radius * SS, fill=255)
    return big.resize(size, Image.LANCZOS)


def circle_mask(size, centre, radius):
    w, h = size
    big = Image.new("L", (w * SS, h * SS), 0)
    cx, cy = centre[0] * SS, centre[1] * SS
    ImageDraw.Draw(big).ellipse([cx - radius * SS, cy - radius * SS, cx + radius * SS, cy + radius * SS], fill=255)
    return big.resize(size, Image.LANCZOS)


def screen_card(path, height, radius, border=(205, 220, 212), border_w=2):
    img = Image.open(path).convert("RGBA")
    img = img.resize((round(img.width * height / img.height), height), Image.LANCZOS)
    outer = rounded_mask(img.size, radius)
    inner = rounded_mask(img.size, radius - border_w, inset=border_w)
    img.putalpha(outer)
    edge = Image.new("RGBA", img.size, border + (0,))
    edge.putalpha(ImageChops.subtract(outer, inner))
    return Image.alpha_composite(img, edge)


def chat_card(path, scale):
    """The FitBot window and its round close button, cut out of the page behind them."""
    img = Image.open(path).convert("RGBA").crop((45, 13, 429, 577))
    mask = ImageChops.lighter(
        rounded_mask((384, 500), 16).crop((0, 0, 384, 564)),
        circle_mask(img.size, (355.5, 535.5), 28.5),
    )
    img.putalpha(mask)
    return img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)


def with_shadow(layer, blur=20, offset=(0, 18), opacity=0.30):
    pad = blur * 3
    out = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0))
    shadow_alpha = Image.new("L", out.size, 0)
    shadow_alpha.paste(layer.getchannel("A").point(lambda a: round(a * opacity)), (pad + offset[0], pad + offset[1]))
    shadow = Image.new("RGBA", out.size, (16, 52, 38, 0))
    shadow.putalpha(shadow_alpha.filter(ImageFilter.GaussianBlur(blur)))
    out = Image.alpha_composite(out, shadow)
    out.alpha_composite(layer, (pad, pad))
    return out


def place(canvas, layer, centre, angle=0.0, **shadow):
    if angle:
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    layer = with_shadow(layer, **shadow)
    canvas.alpha_composite(layer, (round(centre[0] - layer.width / 2), round(centre[1] - layer.height / 2)))


def background():
    top_left, bottom_right = (222, 242, 232), (246, 251, 248)
    down = Image.linear_gradient("L").resize((W, H))
    across = Image.linear_gradient("L").rotate(90).resize((W, H))
    grad = ImageChops.add(down, across, scale=2)
    bg = Image.composite(Image.new("RGB", (W, H), bottom_right), Image.new("RGB", (W, H), top_left), grad)
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.28, H * 0.12, W * 0.78, H * 0.92], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = Image.composite(Image.new("RGB", (W, H), GREEN), bg, glow)
    canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    canvas.paste(bg, (0, 0), rounded_mask((W, H), 36))
    return canvas


def main():
    canvas = background()
    place(canvas, screen_card(HERE / "fig2_workouts_raw.png", 700, 30), (420, 468), angle=7)
    place(canvas, screen_card(HERE / "fig2_home_raw.png", 790, 32), (765, 452), blur=24, offset=(0, 22))
    place(canvas, chat_card(HERE / "fig2_fitbot_raw.png", 0.98), (1175, 520), angle=-5, blur=24, offset=(0, 22),
          opacity=0.34)
    canvas.convert("RGB").save(HERE / "report_fitness_collage.png")
    print("saved report_fitness_collage.png", canvas.size)


main()
