
import numpy as np
from geometry import CUBE_VERTICES, CUBE_TRIANGLES
from transforms import translation, scale


class Particles:

    def __init__(self):
        self.particles = []
        self.rng = np.random.default_rng()

    def emit(self, position, color, count=10):

        for _ in range(count):

            velocity = self.rng.uniform(-1.5, 1.5, 3)
            velocity[1] = self.rng.uniform(1.5, 3.0)

            self.particles.append({
                "position": np.array(position, dtype=float),
                "velocity": velocity,
                "life": 0.8,
                "color": color
            })

    def update(self, dt):

        for p in self.particles:

            p["velocity"][1] -= 4.0 * dt
            p["position"] += p["velocity"] * dt
            p["life"] -= dt

        self.particles = [
            p for p in self.particles
            if p["life"] > 0
        ]

    def draw(self, renderer, view, projection, perspective):

        for p in self.particles:

            size = 0.12 * p["life"] / 0.8

            model = (
                translation(*p["position"])
                @ scale(size, size, size)
            )

            colors = np.tile(p["color"], (12, 1))

            renderer.draw_mesh(
                CUBE_VERTICES,
                CUBE_TRIANGLES,
                model,
                view,
                projection,
                colors,
                perspective
            )

