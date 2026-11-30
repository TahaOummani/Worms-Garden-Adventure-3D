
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


# 2. Convert wall flags into individual 3D boxes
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


# 3. Individual walls for collision detection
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
                    boxes.append(
                        wall_box(col, row, direction)
                    )

    return boxes


# 4. Find continuous wall segments
def continuous_runs(flags):

    start = None

    for i, exists in enumerate(list(flags) + [False]):

        if exists and start is None:
            start = i

        elif not exists and start is not None:

            yield start, i

            start = None


# 5. Merge continuous walls into larger boxes
def build_merged_wall_boxes(maze):

    rows = len(maze)
    cols = len(maze[0])

    h = WALL_HEIGHT
    t = WALL_WIDTH

    boxes = []

    # Horizontal walls along the X axis
    for row in range(rows + 1):

        flags = [
            maze[row][col]["walls"]["N"]
            if row < rows
            else maze[rows - 1][col]["walls"]["S"]
            for col in range(cols)
        ]

        for start, end in continuous_runs(flags):

            length = (end - start) * CELL

            center = (
                (start + end) * CELL / 2,
                h / 2,
                row * CELL
            )

            size = (length, h, t)

            boxes.append((center, size))

    # Vertical walls along the Z axis
    for col in range(cols + 1):

        flags = [
            maze[row][col]["walls"]["W"]
            if col < cols
            else maze[row][cols - 1]["walls"]["E"]
            for row in range(rows)
        ]

        for start, end in continuous_runs(flags):

            length = (end - start) * CELL

            center = (
                col * CELL,
                h / 2,
                (start + end) * CELL / 2
            )

            size = (t, h, length)

            boxes.append((center, size))

    return boxes


# 6. Create optimized wall transformation matrices
def build_wall_models(maze):

    models = []

    for center, size in build_merged_wall_boxes(maze):

        model = translation(*center) @ scale(*size)

        models.append(model)

    return models


# 7. Build a single optimized maze mesh
def build_maze_mesh(maze):

    from geometry import CUBE_VERTICES, CUBE_TRIANGLES

    vertices = []
    triangles = []

    homogeneous = np.column_stack(
        (CUBE_VERTICES, np.ones(len(CUBE_VERTICES)))
    )

    for model in build_wall_models(maze):

        offset = len(vertices)

        transformed = (model @ homogeneous.T).T[:, :3]

        vertices.extend(transformed)

        triangles.extend(
            np.asarray(CUBE_TRIANGLES) + offset
        )

    return (
        np.asarray(vertices, dtype=float),
        np.asarray(triangles, dtype=int)
    )


# 8. Numerical tests
if __name__ == "__main__":

    COLS = 23
    ROWS = 15

    maze = generate_maze(COLS, ROWS, seed=42)

    original_boxes = build_wall_boxes(maze)
    merged_boxes = build_merged_wall_boxes(maze)

    models = build_wall_models(maze)

    vertices, triangles = build_maze_mesh(maze)

    # Every cell must be visited
    assert all(
        cell["visited"]
        for row in maze
        for cell in row
    )

    # Entrance and exit must remain open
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

    # Original wall count
    assert len(original_boxes) == \
        COLS * ROWS + COLS + ROWS - 1

    # Check that merging preserves total wall length
    original_length = sum(
        max(size[0], size[2])
        for center, size in original_boxes
    )

    merged_length = sum(
        max(size[0], size[2])
        for center, size in merged_boxes
    )

    assert np.isclose(original_length, merged_length)

    assert len(merged_boxes) <= len(original_boxes)
    assert len(models) == len(merged_boxes)
    assert len(triangles) == len(merged_boxes) * 12

    original_triangles = len(original_boxes) * 12
    optimized_triangles = len(triangles)

    reduction = 100 * (
        1 - optimized_triangles / original_triangles
    )

    print("Maze size:", COLS, "x", ROWS)
    print("Total cells:", COLS * ROWS)
    print("Original walls:", len(original_boxes))
    print("Merged walls:", len(merged_boxes))
    print("Original triangles:", original_triangles)
    print("Optimized triangles:", optimized_triangles)
    print(f"Triangle reduction: {reduction:.2f}%")

    print("All cells visited")
    print("Entrance and exit verified")
    print("Wall consistency test PASSED")
    print("Wall merging test PASSED")
    print("Maze generation tests PASSED")
