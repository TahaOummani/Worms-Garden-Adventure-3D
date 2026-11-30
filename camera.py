
import numpy as np
import math


def normalized(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)

    if n < 1e-8:
        raise ValueError("Zero-length vector")

    return v / n


# 1. World-to-camera transformation
def view_matrix(eye, target):

    eye = np.asarray(eye, dtype=float)
    target = np.asarray(target, dtype=float)

    forward = normalized(target - eye)
    right = normalized(np.cross([0, 1, 0], forward))
    up = np.cross(forward, right)

    V = np.eye(4)

    V[0, :3] = right
    V[1, :3] = up
    V[2, :3] = forward

    V[:3, 3] = -V[:3, :3] @ eye

    return V


# 2. Perspective projection matrix
def perspective_matrix(aspect, fov=70):

    f = 1 / math.tan(math.radians(fov) / 2)

    return np.array([
        [f / aspect, 0, 0, 0],
        [0, f, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 1, 0]
    ], dtype=float)


# 3. Orthographic projection matrix
def orthographic_matrix(aspect, size=6):

    return np.array([
        [1 / (size * aspect), 0, 0, 0],
        [0, 1 / size, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ], dtype=float)


# 4. Convert world coordinates to screen coordinates
def project(point, view, projection, width, height):

    point = np.append(point[:3], 1.0)

    camera_point = view @ point

    depth = camera_point[2]

    # Reject points behind the near plane
    if depth <= 0.1:
        return None

    clip = projection @ camera_point

    ndc = clip[:2] / clip[3]

    x = (ndc[0] + 1) * width / 2
    y = (1 - ndc[1]) * height / 2

    return int(x), int(y)


# 5. Numerical camera test
if __name__ == "__main__":

    V = view_matrix([0, 0, 0], [0, 0, 1])

    point = np.array([1, 2, 5, 1])

    result = V @ point

    assert np.allclose(result, point)

    print("Camera matrix test PASSED")