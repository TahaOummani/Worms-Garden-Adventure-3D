
import numpy as np
import random

from transforms import CELL


class Hazards:

    def __init__(self, cols, rows, lake_count=12):

        rng = random.Random(25)

        self.lakes = []

        cells = [
            (col, row)
            for row in range(rows)
            for col in range(1, cols - 1)
        ]

        for col, row in rng.sample(cells, min(lake_count, len(cells))):

            x = (col + 0.5) * CELL
            z = (row + 0.5) * CELL

            self.lakes.append((x, z))

        self.size = 1.25

        vertices = []
        triangles = []

        for x, z in self.lakes:

            h = self.size / 2
            offset = len(vertices)

            vertices.extend([
                [x - h, 0.025, z - h],
                [x + h, 0.025, z - h],
                [x + h, 0.025, z + h],
                [x - h, 0.025, z + h]
            ])

            triangles.extend([
                [offset, offset + 2, offset + 1],
                [offset, offset + 3, offset + 2]
            ])

        self.vertices = np.asarray(vertices, dtype=float)
        self.triangles = np.asarray(triangles, dtype=int)

    def collision(self, worm):

        if worm.position[1] - worm.radius > 0.15:
            return False

        x, y, z = worm.position

        for lx, lz in self.lakes:

            if (
                abs(x - lx) < self.size / 2
                and abs(z - lz) < self.size / 2
            ):
                return True

        return False

    def draw(self, renderer, view, projection,
             perspective, time):

        brightness = int(15 * np.sin(time * 3))

        color = (
            35,
            135 + brightness,
            220 + brightness
        )

        colors = np.tile(
            color, (len(self.triangles), 1)
        )

        renderer.draw_mesh(
            self.vertices,
            self.triangles,
            np.eye(4),
            view,
            projection,
            colors,
            perspective
        )
