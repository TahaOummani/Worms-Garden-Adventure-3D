
import numpy as np

AMBIENT = 0.35
DIFFUSE = 0.65

LIGHT_DIRECTION = np.array(
    [0.5, 1.0, -0.4], dtype=float
)

LIGHT_DIRECTION /= np.linalg.norm(LIGHT_DIRECTION)


def calculate_normals(vertices, triangles):

    faces = vertices[np.asarray(triangles)]

    edge1 = faces[:, 1] - faces[:, 0]
    edge2 = faces[:, 2] - faces[:, 0]

    normals = np.cross(edge1, edge2)

    lengths = np.linalg.norm(
        normals, axis=1, keepdims=True
    )

    return normals / np.maximum(lengths, 1e-10)


def calculate_lighting(vertices, triangles):

    normals = calculate_normals(
        vertices, triangles
    )

    diffuse = np.maximum(
        normals @ LIGHT_DIRECTION, 0.0
    )

    intensity = AMBIENT + DIFFUSE * diffuse

    return np.clip(intensity, 0.0, 1.0)


def shade_mesh(vertices, triangles, colors):

    intensity = calculate_lighting(
        vertices, triangles
    )

    colors = np.asarray(colors, dtype=float)

    shaded = colors * intensity[:, None]

    return np.clip(shaded, 0, 255).astype(
        np.uint8
    )


if __name__ == "__main__":

    vertices = np.array([
        [0, 0, 0],
        [0, 0, 1],
        [1, 0, 0]
    ], dtype=float)

    triangles = np.array([[0, 1, 2]])

    normals = calculate_normals(
        vertices, triangles
    )

    assert np.allclose(normals[0], [0, 1, 0])

    intensity = calculate_lighting(
        vertices, triangles
    )

    assert AMBIENT <= intensity[0] <= 1.0

    print("Surface normal test PASSED")
    print("Lighting intensity:", intensity)
    print("Lighting test PASSED")
