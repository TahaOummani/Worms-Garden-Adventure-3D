
import numpy as np
import math
import random

from transforms import translation, rotation_y


class Birds:

    def __init__(self, width, depth, bird_count=6):

        rng = random.Random(42)

        self.birds = [
            (
                rng.uniform(2, width - 2),
                rng.uniform(2, depth - 2),
                rng.uniform(2.5, 4.0),
                rng.uniform(0, 6.28)
            )
            for _ in range(bird_count)
        ]

        self.triangles = np.array([
            [0, 1, 2],
            [0, 3, 1],
            [0, 2, 1],
            [0, 1, 3]
        ])

        self.colors = np.tile(
            (65, 45, 30), (4, 1)
        )

    def draw(self, renderer, view, projection,
             perspective, time):

        flap = math.sin(time * 9) * 0.25

        vertices = np.array([
            [0, 0, 0.25],
            [0, 0, -0.25],
            [-0.55, flap, -0.05],
            [0.55, flap, -0.05]
        ])

        for x, z, height, phase in self.birds:

            angle = time * 0.7 + phase

            bx = x + math.cos(angle) * 1.5
            bz = z + math.sin(angle) * 1.5

            model = (
                translation(bx, height, bz)
                @ rotation_y(-angle)
            )

            renderer.draw_mesh(
                vertices,
                self.triangles,
                model,
                view,
                projection,
                self.colors,
                perspective
            )
