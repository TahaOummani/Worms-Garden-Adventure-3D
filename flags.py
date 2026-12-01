
import numpy as np
import math

from geometry import CUBE_VERTICES, CUBE_TRIANGLES
from transforms import translation, scale


def draw_flag(renderer, view, projection,
              perspective, position, color, time):

    x, y, z = position

    # Flag pole
    model = (
        translation(x, 1.25, z)
        @ scale(0.07, 2.5, 0.07)
    )

    pole_colors = np.tile(
        (180, 180, 180),
        (len(CUBE_TRIANGLES), 1)
    )

    renderer.draw_mesh(
        CUBE_VERTICES,
        CUBE_TRIANGLES,
        model,
        view,
        projection,
        pole_colors,
        perspective
    )

    # Animated flag fabric
    wave = math.sin(time * 5) * 0.15

    vertices = np.array([
        [0, 2.45, 0],
        [0.95, 2.45, wave],
        [0.75, 2.10, wave],
        [0.95, 1.75, wave],
        [0, 1.75, 0]
    ], dtype=float)

    triangles = np.array([
        [0, 1, 2],
        [0, 2, 4],
        [2, 3, 4],
        [2, 1, 0],
        [4, 2, 0],
        [4, 3, 2]
    ])

    colors = np.tile(color, (len(triangles), 1))

    renderer.draw_mesh(
        vertices,
        triangles,
        translation(x, 0, z),
        view,
        projection,
        colors,
        perspective
    )
