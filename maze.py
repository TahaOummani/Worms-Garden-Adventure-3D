
import random
import numpy as np

from transforms import translation, scale, CELL

WALL_HEIGHT = 1.55
WALL_WIDTH = 0.38

DIRECTIONS = {
    "N": (0, -1, "S"),
    "E": (1, 0, "W"),
    "S": (0, 1, "N"),
    "W": (-1, 0, "E")
}


# 1. Generate a maze using DFS
def generate_maze(cols=3, rows=3, seed=42):

    rng = random.Random(seed)

    maze = [
        [
            {
                "walls": {
                    "N": True,
                    "E": True,
                    "S": True,
                    "W": True
                },
                "visited": False
            }
            for x in range(cols)
        ]
        for y in range(rows)
    ]

    start = (0, rows // 2)
    finish = (cols - 1, rows // 2)

    stack = [start]

    sx, sy = start
    maze[sy][sx]["visited"] = True

    while stack:

        x, y = stack[-1]
        neighbors = []

        for direction, (dx, dy, opposite) in DIRECTIONS.items():

            nx = x + dx
            ny = y + dy

            if (
                0 <= nx < cols
                and 0 <= ny < rows
                and not maze[ny][nx]["visited"]
            ):

                neighbors.append(
                    (nx, ny, direction, opposite)
                )

        if neighbors:

            nx, ny, direction, opposite = rng.choice(
                neighbors
            )

            maze[y][x]["walls"][direction] = False
            maze[ny][nx]["walls"][opposite] = False

            maze[ny][nx]["visited"] = True

            stack.append((nx, ny))

        else:

            stack.pop()

    # Entrance and exit
    maze[start[1]][start[0]]["walls"]["W"] = False
    maze[finish[1]][finish[0]]["walls"]["E"] = False

    return maze


# 2. Convert wall flags into 3D boxes
def wall_box(col, row, direction):

    x = col * CELL
    z = row * CELL

    h = WALL_HEIGHT
    t = WALL_WIDTH

    if direction == "N":

        return (
            (x + CELL / 2, h / 2, z),
            (CELL, h, t)
        )

    if direction == "S":

        return (
            (x + CELL / 2, h / 2, z + CELL),
            (CELL, h, t)
        )

    if direction == "W":

        return (
            (x, h / 2, z + CELL / 2),
            (t, h, CELL)
        )

    if direction == "E":

        return (
            (x + CELL, h / 2, z + CELL / 2),
            (t, h, CELL)
        )

    raise ValueError("Unknown wall direction")


# 3. Collect walls without duplicates
def build_wall_boxes(maze):

    rows = len(maze)
    cols = len(maze[0])

    boxes = []

    for row in range(rows):

        for col in range(cols):

            walls = maze[row][col]["walls"]

            directions = ["N", "W"]

            if col == cols - 1:
                directions.append("E")

            if row == rows - 1:
                directions.append("S")

            for direction in directions:

                if walls[direction]:

                    center, size = wall_box(
                        col, row, direction
                    )

                    boxes.append((center, size))

    return boxes


# 4. Create wall transformation matrices
def build_wall_models(maze):

    models = []

    for center, size in build_wall_boxes(maze):

        model = translation(*center) @ scale(*size)

        models.append(model)

    return models


# 5. Numerical tests
if __name__ == "__main__":

    COLS = 3
    ROWS = 3

    maze = generate_maze(COLS, ROWS)

    boxes = build_wall_boxes(maze)
    models = build_wall_models(maze)

    print("Maze size:", COLS, "x", ROWS)
    print("Total cells:", COLS * ROWS)
    print("Total walls:", len(boxes))

    # Every cell must be visited
    assert all(
        cell["visited"]
        for row in maze
        for cell in row
    )

    # Entrance and exit must be open
    assert not maze[ROWS // 2][0]["walls"]["W"]
    assert not maze[ROWS // 2][-1]["walls"]["E"]

    # Check shared wall consistency
    for row in range(ROWS):

        for col in range(COLS):

            walls = maze[row][col]["walls"]

            if col < COLS - 1:
                assert walls["E"] == \
                    maze[row][col + 1]["walls"]["W"]

            if row < ROWS - 1:
                assert walls["S"] == \
                    maze[row + 1][col]["walls"]["N"]

    # Perfect maze wall count with two entrances
    assert len(boxes) == COLS * ROWS + COLS + ROWS - 1

    assert len(models) == len(boxes)

    print("All cells visited")
    print("Entrance and exit verified")
    print("Wall consistency test PASSED")
    print("Wall geometry test PASSED")
    print("Maze generation tests PASSED")
