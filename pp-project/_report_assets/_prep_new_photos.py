"""Report-sized copies of the photos in new/: cropped, number plates and bus addresses blurred,
and the school name and logo cropped off."""
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
NEW = HERE / "new"

# (file in new/, crop box, boxes to blur in the original's pixels, output name)
TRAFFIC = [
    ("traffic_flyover.jpg", (0, 200, 768, 712),
     [(566, 596, 674, 632), (154, 658, 207, 690)], "photo_traffic_1.jpg"),
    ("traffic_bmtc.jpg", (140, 220, 635, 550), [], "photo_traffic_2.jpg"),
    ("traffic_school_buses.jpg", (80, 262, 617, 620),
     [(293, 549, 417, 590), (148, 302, 254, 348), (500, 402, 617, 472)], "photo_traffic_3.jpg"),
]


def blur(im: Image.Image, boxes) -> Image.Image:
    im = im.copy()
    for box in boxes:
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(7)), box[:2])
    return im


def main() -> None:
    for name, crop, boxes, out in TRAFFIC:
        im = blur(Image.open(NEW / name).convert("RGB"), boxes).crop(crop)
        im.save(HERE / out, quality=92)
        print(out, im.size)

    # Photographed sideways; the logo above the top red line is cropped off
    sketch = Image.open(NEW / "sketch.jpg").convert("RGB").rotate(90, expand=True)
    sketch = sketch.crop((0, 108, sketch.width, sketch.height))
    sketch.save(HERE / "photo_sketch.jpg", quality=92)
    print("photo_sketch.jpg", sketch.size)

    # The copy with the friend's head covered; the paper at the right edge is cropped off
    tester = Image.open(NEW / "test_user_covered.jpg").convert("RGB").crop((25, 65, 865, 607))
    tester.save(HERE / "photo_tester.jpg", quality=92)
    print("photo_tester.jpg", tester.size)


if __name__ == "__main__":
    main()
