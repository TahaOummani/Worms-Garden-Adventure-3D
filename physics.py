
import numpy as np


def wall_collision(position, radius, wall_boxes):

    x, y, z = position

    for center, size in wall_boxes:

        cx, cy, cz = center
        sx, sy, sz = size

        xmin = cx - sx / 2
        xmax = cx + sx / 2

        zmin = cz - sz / 2
        zmax = cz + sz / 2

        closest_x = np.clip(x, xmin, xmax)
        closest_z = np.clip(z, zmin, zmax)

        dx = x - closest_x
        dz = z - closest_z

        if dx * dx + dz * dz < radius * radius:
            return True

    return False


def move_player(position, movement, radius, walls):

    result = position.copy()

    # Move along X
    candidate = result.copy()
    candidate[0] += movement[0]

    if not wall_collision(candidate, radius, walls):
        result = candidate

    # Move along Z
    candidate = result.copy()
    candidate[2] += movement[2]

    if not wall_collision(candidate, radius, walls):
        result = candidate

    return result


if __name__ == "__main__":

    walls = [
        ((2, 0.775, 2), (0.38, 1.55, 2))
    ]

    assert wall_collision(
        np.array([2.0, 0.4, 2.0]),
        0.3,
        walls
    )

    assert not wall_collision(
        np.array([1.0, 0.4, 2.0]),
        0.3,
        walls
    )

    print("Wall collision test PASSED")
