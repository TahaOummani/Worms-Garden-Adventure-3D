import numpy as np

# Eight vertices of a unit cube
CUBE_VERTICES = np.array([
    [-0.5, -0.5, -0.5],
    [ 0.5, -0.5, -0.5],
    [ 0.5,  0.5, -0.5],
    [-0.5,  0.5, -0.5],
    [-0.5, -0.5,  0.5],
    [ 0.5, -0.5,  0.5],
    [ 0.5,  0.5,  0.5],
    [-0.5,  0.5,  0.5]
], dtype=float)

# Twelve triangles forming six faces
CUBE_TRIANGLES = np.array([
    (0, 2, 1), (0, 3, 2),
    (4, 5, 6), (4, 6, 7),
    (0, 1, 5), (0, 5, 4),
    (3, 6, 2), (3, 7, 6),
    (1, 2, 6), (1, 6, 5),
    (0, 4, 7), (0, 7, 3)
])

# Twelve cube edges for wireframe rendering
CUBE_EDGES = [
    (0, 1), (1, 2), (2, 3), (3, 0),
    (4, 5), (5, 6), (6, 7), (7, 4),
    (0, 4), (1, 5), (2, 6), (3, 7)
]


def face_normal(a, b, c):
    normal = np.cross(b - a, c - a)
    return normal / np.linalg.norm(normal)


if __name__ == "__main__":
    print("Vertices:", len(CUBE_VERTICES))
    print("Triangles:", len(CUBE_TRIANGLES))
    print("Edges:", len(CUBE_EDGES))

    for triangle in CUBE_TRIANGLES:
        a, b, c = CUBE_VERTICES[triangle]
        normal = face_normal(a, b, c)

        center = (a + b + c) / 3

        assert np.dot(normal, center) > 0

    print("All face normals point outward")
    print("Geometry test PASSED")