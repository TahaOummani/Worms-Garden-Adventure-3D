import numpy as np

CELL = 2.0


def cell_center_3d(col, row, height=0.0):
    return np.array([
        (col + 0.5) * CELL,
        height,
        (row + 0.5) * CELL
    ], dtype=float)

def translation(tx, ty, tz):
    M = np.eye(4)
    M[:3, 3] = [tx, ty, tz]
    return M


def rotation_y(angle_rad):
    c = np.cos(angle_rad)
    s = np.sin(angle_rad)

    return np.array([
        [c,  0, s, 0],
        [0,  1, 0, 0],
        [-s, 0, c, 0],
        [0,  0, 0, 1]
    ], dtype=float)


def scale(sx, sy, sz):
    return np.diag([sx, sy, sz, 1.0])

if __name__ == "__main__":
    print("3D coordinate system test")
    print("Cell (0, 0):", cell_center_3d(0, 0))
    print("Cell (2, 1):", cell_center_3d(2, 1))
    print("Start position:", cell_center_3d(0, 7))

    point = np.array([1.0, 0.0, 0.0, 1.0])

    M = translation(2, 0, 3) @ rotation_y(np.pi / 2)

    result = (M @ point)[:3]

    print("Transformation result:", np.round(result, 4))

    assert np.allclose(result, [2, 0, 2])

    print("Transformation test PASSED")