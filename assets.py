
from PIL import Image, ImageDraw
from pathlib import Path
import numpy as np

ASSET_DIR = Path(__file__).parent / "textures"
ASSET_DIR.mkdir(exist_ok=True)

rng = np.random.default_rng(42)


def create_grass():

    size = 128

    noise = rng.integers(
        -25, 26, (size, size, 1)
    )

    base = np.array([65, 125, 45])

    pixels = np.clip(
        base + noise, 0, 255
    ).astype(np.uint8)

    Image.fromarray(pixels).save(
        ASSET_DIR / "grass.png"
    )


def create_stone():

    image = Image.new(
        "RGB", (128, 128), (65, 65, 60)
    )

    draw = ImageDraw.Draw(image)

    for row in range(8):

        offset = 16 if row % 2 else 0

        for col in range(-1, 5):

            x = col * 32 + offset
            y = row * 16

            shade = int(rng.integers(125, 190))

            draw.rectangle(
                (x + 1, y + 1, x + 30, y + 14),
                fill=(shade, shade - 5, shade - 12)
            )

    pixels = np.array(image, dtype=np.int16)

    noise = rng.integers(
        -12, 13, (128, 128, 1)
    )

    pixels = np.clip(
        pixels + noise, 0, 255
    ).astype(np.uint8)

    Image.fromarray(pixels).save(
        ASSET_DIR / "stone.png"
    )


def load_texture(filename):

    image = Image.open(
        ASSET_DIR / filename
    ).convert("RGB")

    return np.array(image)


if __name__ == "__main__":

    create_grass()
    create_stone()

    print("Grass texture created")
    print("Stone texture created")
    print("Textures saved in:", ASSET_DIR)
