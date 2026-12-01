
import numpy as np
import random
import math
import pygame
from pathlib import Path

from transforms import CELL, translation, scale, rotation_y
from geometry import CUBE_VERTICES, CUBE_TRIANGLES


# 1. Generate a low-poly apple mesh
def create_apple_mesh():

    vertices = []
    triangles = []

    sides = 10

    rings = [
        (-0.38, 0.18),
        (-0.28, 0.32),
        (0.00, 0.40),
        (0.25, 0.36),
        (0.35, 0.20)
    ]

    for y, radius in rings:

        for i in range(sides):

            angle = 2 * math.pi * i / sides

            vertices.append([
                radius * math.cos(angle),
                y,
                radius * math.sin(angle)
            ])

    for row in range(len(rings) - 1):

        for i in range(sides):

            a = row * sides + i
            b = row * sides + (i + 1) % sides
            c = a + sides
            d = b + sides

            triangles.extend([
                [a, c, b],
                [b, c, d]
            ])

    # Close bottom and top
    bottom = len(vertices)
    vertices.append([0, -0.40, 0])

    top = len(vertices)
    vertices.append([0, 0.30, 0])

    last = (len(rings) - 1) * sides

    for i in range(sides):

        j = (i + 1) % sides

        triangles.append([bottom, i, j])
        triangles.append([top, last + j, last + i])

    return (
        np.asarray(vertices, dtype=float),
        np.asarray(triangles, dtype=int)
    )


APPLE_VERTICES, APPLE_TRIANGLES = create_apple_mesh()

def create_coin_mesh():

    vertices = []
    triangles = []
    sides = 10

    for z in [-0.06, 0.06]:

        for i in range(sides):

            angle = 2 * math.pi * i / sides

            vertices.append([
                0.23 * math.cos(angle),
                0.23 * math.sin(angle),
                z
            ])

    for i in range(sides):

        j = (i + 1) % sides

        triangles.extend([
            [i, j, j + sides],
            [i, j + sides, i + sides]
        ])

    for i in range(1, sides - 1):

        triangles.extend([
            [0, i + 1, i],
            [sides, sides + i, sides + i + 1]
        ])

    return np.array(vertices), np.array(triangles)


COIN_VERTICES, COIN_TRIANGLES = create_coin_mesh()


def load_sound(filename):

    for path in [Path("assets") / filename, Path(filename)]:

        if path.exists():

            try:
                return pygame.mixer.Sound(str(path))
            except pygame.error:
                return None

    return None



# 2. Manage collectible apples
class Collectibles:

    def __init__(self, cols, rows, hazards, apple_count=12, coin_count=30):

        rng = random.Random(42)

        self.apples = []
        self.collected = 0
        self.score = 0
        self.coins = []
        self.coins_collected = 0

        self.apple_sound = load_sound("AppleSound.mp3")
        self.coin_sound = load_sound("CoinSound.mp3")

        cells = []

        for row in range(rows):

            for col in range(1, cols - 1):

                x = (col + 0.5) * CELL
                z = (row + 0.5) * CELL

                if any(
                    abs(x - lx) < CELL / 2
                    and abs(z - lz) < CELL / 2
                    for lx, lz in hazards.lakes
                ):
                    continue

                cells.append((x, z))

        for x, z in rng.sample(cells, min(apple_count, len(cells))):

            self.apples.append(
                np.array([x, 0.55, z])
            )
         # Generate coins away from apples and water
        coin_cells = [
            (x, z) for x, z in cells
            if not any(
                abs(x - apple[0]) < 0.5
                and abs(z - apple[2]) < 0.5
                for apple in self.apples
            )
        ]

        for x, z in rng.sample(
            coin_cells, min(coin_count, len(coin_cells))
        ):

            self.coins.append(
                np.array([x, 0.45, z])
            )

    # 3. Apple collection
    
    
    def update(self, worm):

        collected_now = False

        # Collect apples
        for i in range(len(self.apples) - 1, -1, -1):

            if np.linalg.norm(
                worm.position - self.apples[i]
            ) < 0.75:

                self.apples.pop(i)
                self.collected += 1
                self.score += 100
                collected_now = True

                if self.apple_sound:
                    self.apple_sound.play()

        # Collect coins
        for i in range(len(self.coins) - 1, -1, -1):

            if np.linalg.norm(
                worm.position - self.coins[i]
            ) < 0.60:

                self.coins.pop(i)
                self.coins_collected += 1
                self.score += 10

                if self.coin_sound:
                    self.coin_sound.play()

        return collected_now



    # 4. Render apples
    def draw(self, renderer, view, projection,
             perspective, time):

        for apple in self.apples:

            position = apple.copy()

            position[1] += 0.08 * math.sin(time * 3)

            model = (
                translation(*position)
                @ rotation_y(time * 1.5)
            )

            # Red apple body
            colors = np.tile(
                (220, 30, 35),
                (len(APPLE_TRIANGLES), 1)
            )

            renderer.draw_mesh(
                APPLE_VERTICES,
                APPLE_TRIANGLES,
                model,
                view,
                projection,
                colors,
                perspective
            )

            # Brown stem
            stem_model = (
                model
                @ translation(0, 0.40, 0)
                @ scale(0.07, 0.20, 0.07)
            )

            renderer.draw_mesh(
                CUBE_VERTICES,
                CUBE_TRIANGLES,
                stem_model,
                view,
                projection,
                np.tile((100, 60, 25), (12, 1)),
                perspective
            )

            # Green leaf
            leaf_model = (
                model
                @ translation(0.13, 0.46, 0)
                @ scale(0.24, 0.045, 0.12)
            )

            renderer.draw_mesh(
                CUBE_VERTICES,
                CUBE_TRIANGLES,
                leaf_model,
                view,
                projection,
                np.tile((45, 180, 40), (12, 1)),
                perspective
            )

        # Render rotating golden coins
        for coin in self.coins:

            position = coin.copy()

            position[1] += 0.06 * math.sin(time * 4)

            model = (
                translation(*position)
                @ rotation_y(time * 3)
            )

            colors = np.tile(
                (255, 200, 30),
                (len(COIN_TRIANGLES), 1)
            )

            renderer.draw_mesh(
                COIN_VERTICES,
                COIN_TRIANGLES,
                model,
                view,
                projection,
                colors,
                perspective
            )

