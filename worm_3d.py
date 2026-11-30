
import pygame
import random
import math
from pathlib import Path

from pygame.locals import DOUBLEBUF, OPENGL
from OpenGL.GL import *
from OpenGL.GLU import *

# ==================================================
# 1. INITIALIZATION
# ==================================================

pygame.init()

WIDTH, HEIGHT = 1100, 750

pygame.display.set_mode(
    (WIDTH, HEIGHT),
    DOUBLEBUF | OPENGL
)

pygame.display.set_caption(
    "Worm's Garden Adventure - 3D Worm (C: camera)"
)

clock = pygame.time.Clock()

# Find the user's existing assets without requiring them to move files.
ASSET_DIRS = [Path(__file__).resolve().parent, Path.home() / "Desktop",
              Path.home() / "OneDrive" / "Desktop"]


def find_asset(names):
    for folder in ASSET_DIRS:
        for name in names:
            path = folder / name
            if path.is_file():
                return path
    return None


# Desktop file is named MazeSound in the screenshot (not SoundMaze).
music_path = find_asset(["MazeSound.mp3", "SoundMaze.mp3", "MazeSound.wav", "SoundMaze.wav"])
music_enabled = False
try:
    if music_path:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(str(music_path))
        pygame.mixer.music.set_volume(0.35)
        pygame.mixer.music.play(-1)
        music_enabled = True
        print("Background music loaded:", music_path)
    else:
        print("Music not found. Expected MazeSound.mp3 on Desktop or next to this script.")
except pygame.error as exc:
    print("Music could not start:", exc)


# Sound effects for collecting apples and coins.
def load_collect_sound(names):
    path = find_asset(names)
    if not path:
        print("Collect sound not found:", names[0])
        return None
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        effect = pygame.mixer.Sound(str(path))
        effect.set_volume(0.65)
        print("Collect sound loaded:", path)
        return effect
    except pygame.error as exc:
        print("Could not load collect sound:", path, exc)
        return None


apple_sound = load_collect_sound(["AppleSound.mp3", "AppleSound.wav"])
coin_sound = load_collect_sound(["CoinSound.mp3", "CoinSound.wav"])



glEnable(GL_DEPTH_TEST)
glDisable(GL_CULL_FACE)
glCullFace(GL_BACK)
glShadeModel(GL_SMOOTH)

glClearColor(0.53, 0.76, 0.93, 1.0)

# ==================================================
# 2. GAME SETTINGS
# ==================================================

COLS = 23
ROWS = 15

CELL = 2.0

WALL_HEIGHT = 1.55
WALL_WIDTH = 0.38

MAZE_WIDTH = COLS * CELL
MAZE_DEPTH = ROWS * CELL

CENTER_X = MAZE_WIDTH / 2
CENTER_Z = MAZE_DEPTH / 2

START_CELL = (0, ROWS // 2)
FINISH_CELL = (COLS - 1, ROWS // 2)

DIRECTIONS = {
    "N": (0, -1, "S"),
    "E": (1, 0, "W"),
    "S": (0, 1, "N"),
    "W": (-1, 0, "E")
}

maze = []
wall_segments = []
decorations = []

# Camera settings
camera_angle = 35
camera_height = 35.0
camera_distance = 15.0
camera_pitch = 48.0
mouse_dragging = False
last_mouse = (0, 0)

# Fixed random seed gives the same maze each run.
random.seed(42)

# ==================================================
# 3. COLORS
# ==================================================

STONE_COLORS = [
    (0.48, 0.48, 0.43),
    (0.58, 0.56, 0.49),
    (0.66, 0.62, 0.52),
    (0.52, 0.53, 0.49),
    (0.73, 0.68, 0.57),
    (0.43, 0.46, 0.44)
]

GRASS_COLORS = [
    (0.22, 0.43, 0.17),
    (0.25, 0.48, 0.19),
    (0.28, 0.51, 0.20),
    (0.20, 0.40, 0.16)
]

DIRT_COLORS = [
    (0.43, 0.34, 0.23),
    (0.48, 0.38, 0.25),
    (0.51, 0.41, 0.29)
]

FLOWER_COLORS = [
    (1.0, 0.78, 0.18),
    (0.95, 0.35, 0.45),
    (0.80, 0.50, 0.95),
    (1.0, 0.95, 0.80)
]

# ==================================================
# 4. GENERATE MAZE
# ==================================================

def generate_maze():
    global maze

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
            for x in range(COLS)
        ]
        for y in range(ROWS)
    ]

    stack = [START_CELL]

    sx, sy = START_CELL
    maze[sy][sx]["visited"] = True

    while stack:
        x, y = stack[-1]
        neighbors = []

        for direction, (dx, dy, opposite) in DIRECTIONS.items():

            nx = x + dx
            ny = y + dy

            if (
                0 <= nx < COLS
                and 0 <= ny < ROWS
                and not maze[ny][nx]["visited"]
            ):
                neighbors.append(
                    (nx, ny, direction, opposite)
                )

        if neighbors:
            nx, ny, direction, opposite = random.choice(
                neighbors
            )

            maze[y][x]["walls"][direction] = False
            maze[ny][nx]["walls"][opposite] = False

            maze[ny][nx]["visited"] = True

            stack.append((nx, ny))

        else:
            stack.pop()

    # Entrance and exit
    maze[START_CELL[1]][START_CELL[0]]["walls"]["W"] = False
    maze[FINISH_CELL[1]][FINISH_CELL[0]]["walls"]["E"] = False


# ==================================================
# 5. BASIC 3D BOX
# ==================================================

def draw_box(x, y, z, w, h, d, color):

    x1 = x - w / 2
    x2 = x + w / 2

    y1 = y
    y2 = y + h

    z1 = z - d / 2
    z2 = z + d / 2

    r, g, b = color

    # Each face has a different brightness.
    # This creates simple shading without shaders.
    faces = [
        (
            (x1, y2, z1),
            (x1, y2, z2),
            (x2, y2, z2),
            (x2, y2, z1),
            1.15
        ),
        (
            (x1, y1, z2),
            (x1, y1, z1),
            (x2, y1, z1),
            (x2, y1, z2),
            0.45
        ),
        (
            (x1, y1, z2),
            (x2, y1, z2),
            (x2, y2, z2),
            (x1, y2, z2),
            0.85
        ),
        (
            (x2, y1, z1),
            (x1, y1, z1),
            (x1, y2, z1),
            (x2, y2, z1),
            0.65
        ),
        (
            (x1, y1, z1),
            (x1, y1, z2),
            (x1, y2, z2),
            (x1, y2, z1),
            0.70
        ),
        (
            (x2, y1, z2),
            (x2, y1, z1),
            (x2, y2, z1),
            (x2, y2, z2),
            0.95
        )
    ]

    glBegin(GL_QUADS)

    for face in faces:

        brightness = face[4]

        glColor3f(
            min(r * brightness, 1),
            min(g * brightness, 1),
            min(b * brightness, 1)
        )

        for vertex in face[:4]:
            glVertex3fv(vertex)

    glEnd()


# ==================================================
# 6. 3D SPHERE
# ==================================================

def draw_sphere(x, y, z, radius, color):

    glPushMatrix()

    glTranslatef(x, y, z)
    glColor3fv(color)

    sphere = gluNewQuadric()
    gluSphere(sphere, radius, 10, 8)
    gluDeleteQuadric(sphere)

    glPopMatrix()


# ==================================================
# 7. STONE BRICK WALLS
# ==================================================

def draw_stone_wall(x, z, length, horizontal):

    # Build each wall from individual stone bricks.
    brick_length = 0.65
    brick_height = 0.38

    layers = 4

    for layer in range(layers):

        y = layer * brick_height

        # Alternate brick joints between layers.
        offset = 0 if layer % 2 == 0 else brick_length / 2

        position = -length / 2 - offset

        while position < length / 2:

            left = max(position, -length / 2)
            right = min(
                position + brick_length,
                length / 2
            )

            actual_length = right - left

            if actual_length > 0.05:

                center = (left + right) / 2

                color = random.choice(STONE_COLORS)

                if horizontal:
                    draw_box(
                        x + center,
                        y,
                        z,
                        actual_length - 0.025,
                        brick_height - 0.025,
                        WALL_WIDTH,
                        color
                    )

                else:
                    draw_box(
                        x,
                        y,
                        z + center,
                        WALL_WIDTH,
                        brick_height - 0.025,
                        actual_length - 0.025,
                        color
                    )

            position += brick_length

    # Dark stone foundation
    if horizontal:
        draw_box(
            x, -0.12, z,
            length, 0.15, WALL_WIDTH + 0.12,
            (0.28, 0.29, 0.26)
        )
    else:
        draw_box(
            x, -0.12, z,
            WALL_WIDTH + 0.12, 0.15, length,
            (0.28, 0.29, 0.26)
        )


# ==================================================
# 8. PREPARE WALL SEGMENTS
# ==================================================

def prepare_walls():

    wall_segments.clear()

    for row in range(ROWS):
        for col in range(COLS):

            x = col * CELL
            z = row * CELL

            walls = maze[row][col]["walls"]

            if walls["N"]:
                wall_segments.append(
                    (x + CELL / 2, z, CELL, True)
                )

            if walls["W"]:
                wall_segments.append(
                    (x, z + CELL / 2, CELL, False)
                )

            if col == COLS - 1 and walls["E"]:
                wall_segments.append(
                    (x + CELL, z + CELL / 2, CELL, False)
                )

            if row == ROWS - 1 and walls["S"]:
                wall_segments.append(
                    (x + CELL / 2, z + CELL, CELL, True)
                )


# ==================================================
# 9. DRAW GROUND
# ==================================================

def draw_ground():

    # Large grass base
    draw_box(
        CENTER_X,
        -0.35,
        CENTER_Z,
        MAZE_WIDTH + 5,
        0.30,
        MAZE_DEPTH + 5,
        (0.18, 0.37, 0.14)
    )

    # Individual ground tiles
    for row in range(ROWS):
        for col in range(COLS):

            x = col * CELL + CELL / 2
            z = row * CELL + CELL / 2

            color = GRASS_COLORS[
                (row * 7 + col * 3) % len(GRASS_COLORS)
            ]

            draw_box(
                x, -0.045, z,
                CELL - 0.04,
                0.04,
                CELL - 0.04,
                color
            )

            # Dirt path in the center of each cell
            draw_box(
                x, -0.005, z,
                CELL * 0.72,
                0.015,
                CELL * 0.72,
                DIRT_COLORS[
                    (row + col) % len(DIRT_COLORS)
                ]
            )


# ==================================================
# 10. BUSHES
# ==================================================

def draw_bush(x, z, size=1):

    draw_sphere(
        x, 0.23 * size, z,
        0.34 * size,
        (0.12, 0.35, 0.12)
    )

    draw_sphere(
        x - 0.20 * size,
        0.27 * size,
        z,
        0.28 * size,
        (0.19, 0.48, 0.16)
    )

    draw_sphere(
        x + 0.19 * size,
        0.30 * size,
        z + 0.08 * size,
        0.27 * size,
        (0.25, 0.54, 0.19)
    )


# ==================================================
# 11. FLOWERS
# ==================================================

def draw_flower(x, z, color):

    # Stem
    draw_box(
        x, 0, z,
        0.045, 0.30, 0.045,
        (0.12, 0.43, 0.13)
    )

    # Petals
    for angle in range(0, 360, 72):

        rad = math.radians(angle)

        px = x + math.cos(rad) * 0.10
        pz = z + math.sin(rad) * 0.10

        draw_sphere(
            px, 0.34, pz,
            0.09, color
        )

    draw_sphere(
        x, 0.35, z,
        0.08,
        (1.0, 0.82, 0.12)
    )


# ==================================================
# 12. TREES
# ==================================================

def draw_tree(x, z, size=1):

    # Trunk
    draw_box(
        x, 0, z,
        0.28 * size,
        1.15 * size,
        0.28 * size,
        (0.37, 0.23, 0.12)
    )

    # Leaf canopy
    draw_sphere(
        x,
        1.55 * size,
        z,
        0.76 * size,
        (0.13, 0.37, 0.13)
    )

    draw_sphere(
        x - 0.30 * size,
        1.35 * size,
        z,
        0.52 * size,
        (0.18, 0.46, 0.15)
    )

    draw_sphere(
        x + 0.30 * size,
        1.40 * size,
        z,
        0.55 * size,
        (0.24, 0.51, 0.17)
    )


# ==================================================
# 13. ROCKS
# ==================================================

def draw_rock(x, z, size):

    draw_sphere(
        x,
        0.12 * size,
        z,
        0.25 * size,
        (0.42, 0.43, 0.40)
    )


# ==================================================
# 14. GENERATE DECORATIONS
# ==================================================

def generate_decorations():

    decorations.clear()

    # Place decorations outside the maze.
    # This keeps maze corridors unobstructed.

    for i in range(75):

        side = random.randint(0, 3)

        if side == 0:
            x = random.uniform(-2.2, -0.6)
            z = random.uniform(-2, MAZE_DEPTH + 2)

        elif side == 1:
            x = random.uniform(
                MAZE_WIDTH + 0.6,
                MAZE_WIDTH + 2.2
            )
            z = random.uniform(-2, MAZE_DEPTH + 2)

        elif side == 2:
            x = random.uniform(-2, MAZE_WIDTH + 2)
            z = random.uniform(-2.2, -0.6)

        else:
            x = random.uniform(-2, MAZE_WIDTH + 2)
            z = random.uniform(
                MAZE_DEPTH + 0.6,
                MAZE_DEPTH + 2.2
            )

        # Keep the entrance and exit clear.
        entrance_z = (
            START_CELL[1] + 0.5
        ) * CELL

        if (
            (x < 0 or x > MAZE_WIDTH)
            and abs(z - entrance_z) < 1.4
        ):
            continue

        kind = random.choice([
            "bush",
            "bush",
            "flower",
            "rock",
            "tree"
        ])

        size = random.uniform(0.65, 1.15)

        color = random.choice(FLOWER_COLORS)

        decorations.append(
            (kind, x, z, size, color)
        )


def draw_decorations():

    for kind, x, z, size, color in decorations:

        if kind == "bush":
            draw_bush(x, z, size)

        elif kind == "flower":
            draw_flower(x, z, color)

        elif kind == "tree":
            draw_tree(x, z, size)

        elif kind == "rock":
            draw_rock(x, z, size)


# ==================================================
# 15. START AND FINISH MARKERS
# ==================================================

def draw_markers():

    start_x = CELL / 2
    start_z = (START_CELL[1] + 0.5) * CELL

    finish_x = (COLS - 0.5) * CELL
    finish_z = (FINISH_CELL[1] + 0.5) * CELL

    # Start marker
    draw_box(
        start_x, 0, start_z,
        0.45, 0.08, 0.45,
        (0.15, 0.85, 0.25)
    )

    # Finish marker
    draw_box(
        finish_x, 0, finish_z,
        0.45, 0.08, 0.45,
        (0.95, 0.20, 0.20)
    )

    # Finish flagpole
    draw_box(
        finish_x, 0, finish_z,
        0.08, 2.3, 0.08,
        (0.85, 0.85, 0.85)
    )

    # Red flag
    draw_box(
        finish_x + 0.35,
        1.65,
        finish_z,
        0.70, 0.45, 0.045,
        (0.90, 0.12, 0.14)
    )


# ==================================================
# 16. CAMERA
# ==================================================

def setup_camera():
    """Orbit camera: mouse drag rotates, mouse wheel zooms."""
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(55, WIDTH / HEIGHT, 0.1, 300)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # Full map is a high, distant perspective view; follow stays near worm.
    target_x = CENTER_X if map_camera or not follow_camera else player_x
    target_z = CENTER_Z if map_camera or not follow_camera else player_z
    radius = camera_distance * (1.75 if map_camera else 1.0)
    pitch = math.radians(camera_pitch if not map_camera else max(camera_pitch, 60))
    yaw = math.radians(camera_angle)
    horizontal = radius * math.cos(pitch)
    eye_x = target_x + math.sin(yaw) * horizontal
    eye_z = target_z + math.cos(yaw) * horizontal
    eye_y = 0.4 + radius * math.sin(pitch)
    gluLookAt(eye_x, eye_y, eye_z, target_x, 0.2, target_z, 0, 1, 0)


# ==================================================
# 17. 3D WORM AND MOVEMENT
# ==================================================

PLAYER_RADIUS = 0.34
PLAYER_SPEED = 6.0
JUMP_SPEED = 5.8
GRAVITY = 15.0

player_x = (START_CELL[0] + 0.5) * CELL
player_z = (START_CELL[1] + 0.5) * CELL
player_y = 0.0
vertical_speed = 0.0
facing = (1.0, 0.0)  # Forward direction in X/Z
follow_camera = True
map_camera = False
score = 0
level = 1
apples = []
birds = []
water_cells = set()
game_time = 0.0
level_time = 0.0
coins = []
coins_collected = 0
apples_collected = 0


def hits_wall(x, z):
    """Test the worm's circular footprint against every nearby wall."""
    r = PLAYER_RADIUS
    if x - r < 0 or x + r > MAZE_WIDTH:
        return True
    if z - r < 0 or z + r > MAZE_DEPTH:
        return True

    for wx, wz, length, horizontal in wall_segments:
        half_x = length / 2 if horizontal else WALL_WIDTH / 2
        half_z = WALL_WIDTH / 2 if horizontal else length / 2
        closest_x = max(wx - half_x, min(x, wx + half_x))
        closest_z = max(wz - half_z, min(z, wz + half_z))
        if (x - closest_x)**2 + (z - closest_z)**2 < r*r:
            return True
    return False


def update_player(dt):
    global player_x, player_y, player_z, vertical_speed, facing

    keys = pygame.key.get_pressed()
    # Controls are relative to the maze, just like the original 2D game.
    dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_q] or keys[pygame.K_LEFT])
    dz = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_z] or keys[pygame.K_UP])
    length = math.hypot(dx, dz)
    if length:
        dx /= length
        dz /= length
        facing = (dx, dz)
        speed = PLAYER_SPEED * (1.6 if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else 1)
        step = speed * min(dt, 0.05)
        # Divide movement into small steps to avoid tunneling through walls.
        for _ in range(max(1, math.ceil(step / 0.10))):
            part = step / max(1, math.ceil(step / 0.10))
            if not hits_wall(player_x + dx * part, player_z):
                player_x += dx * part
            if not hits_wall(player_x, player_z + dz * part):
                player_z += dz * part

    if keys[pygame.K_SPACE] and player_y <= 0 and vertical_speed <= 0:
        vertical_speed = JUMP_SPEED
    if player_y > 0 or vertical_speed > 0:
        vertical_speed -= GRAVITY * min(dt, 0.05)
        player_y += vertical_speed * min(dt, 0.05)
        if player_y <= 0:
            player_y = 0
            vertical_speed = 0


def draw_worm():
    # Worm local +X points forward; rotate to the movement direction.
    angle = math.degrees(math.atan2(-facing[1], facing[0]))
    glPushMatrix()
    glTranslatef(player_x, player_y, player_z)
    glRotatef(angle, 0, 1, 0)

    # Five rounded segments, largest near the head.
    for i in range(5):
        x = -i * 0.21
        radius = 0.30 - i * 0.027
        draw_sphere(x, radius + 0.04, 0, radius,
                    (0.22 + i * 0.012, 0.73 - i * 0.045, 0.15))

    # Head, two visible eyes and dark pupils.
    draw_sphere(0.25, 0.42, 0, 0.37, (0.38, 0.91, 0.22))
    for z in (-0.22, 0.22):
        draw_sphere(0.49, 0.57, z, 0.115, (1, 1, 1))
        draw_sphere(0.575, 0.57, z, 0.052, (0.04, 0.07, 0.03))
    # Nose and smile represented by small dark dots.
    draw_sphere(0.605, 0.35, 0, 0.047, (0.09, 0.29, 0.06))
    for z in (-0.12, 0, 0.12):
        draw_sphere(0.56, 0.27 + 0.05 * abs(z) / 0.12 if z else 0.27,
                    z, 0.025, (0.09, 0.29, 0.06))
    glPopMatrix()



# ==================================================
# 18. COLLECTIBLES, BIRDS AND WATER OBSTACLES
# ==================================================

def cell_position(cell):
    col, row = cell
    return ((col + 0.5) * CELL, (row + 0.5) * CELL)


def open_neighbors(cell):
    col, row = cell
    result = []
    for direction, (dx, dz, opposite) in DIRECTIONS.items():
        nc, nr = col + dx, row + dz
        if (0 <= nc < COLS and 0 <= nr < ROWS
                and not maze[row][col]['walls'][direction]):
            result.append((nc, nr))
    return result


def create_objects():
    apples.clear()
    coins.clear()
    birds.clear()
    water_cells.clear()
    cells = [(c, r) for r in range(ROWS) for c in range(COLS)
             if (c, r) not in (START_CELL, FINISH_CELL)
             and abs(c - START_CELL[0]) + abs(r - START_CELL[1]) > 3]
    random.shuffle(cells)
    water_cells.update(cells[:9])
    # More apples throughout the maze, including several near the entrance.
    # Exclude water and the starting cell so collectibles stay reachable.
    safe_cells = cells[9:]
    nearby = sorted(
        [c for c in safe_cells if abs(c[0] - START_CELL[0]) + abs(c[1] - START_CELL[1]) <= 6],
        key=lambda c: abs(c[0] - START_CELL[0]) + abs(c[1] - START_CELL[1])
    )
    chosen = nearby[:4]
    chosen += [c for c in safe_cells if c not in chosen][:12]
    for index, cell in enumerate(chosen):
        x, z = cell_position(cell)
        apples.append({'x': x, 'z': z, 'gold': index in (3, 11), 'taken': False})
    # Golden spinning coins, separate from apples and water.
    occupied = set(chosen) | water_cells
    coin_cells = [cell for cell in cells if cell not in occupied]
    # Keep a few coins reasonably near the starting side.
    coin_cells.sort(key=lambda c: (
        abs(c[0] - START_CELL[0]) + abs(c[1] - START_CELL[1]),
        random.random()
    ))
    for cell in coin_cells[:18]:
        x, z = cell_position(cell)
        coins.append({"x": x, "z": z, "taken": False})

    for cell in cells[13:13 + min(2 + level, 8)]:
        options = open_neighbors(cell)
        if options:
            x, z = cell_position(cell)
            birds.append({'cell': cell, 'target': random.choice(options),
                          'previous': None, 'x': x, 'z': z,
                          'speed': random.uniform(1.1, 1.8)})


def draw_apple(x, z, gold, t):
    glPushMatrix()
    glTranslatef(x, 0.47 + 0.12 * math.sin(t * 3 + x), z)
    glRotatef(t * 75, 0, 1, 0)
    color = (1, 0.73, 0.08) if gold else (0.92, 0.12, 0.09)
    draw_sphere(-0.10, 0, 0, 0.27, color)
    draw_sphere(0.10, 0, 0, 0.27, color)
    draw_box(0, 0.22, 0, 0.055, 0.22, 0.055, (0.35, 0.21, 0.09))
    draw_sphere(0.13, 0.32, 0, 0.12, (0.18, 0.65, 0.16))
    glPopMatrix()


def draw_bird(bird, t):
    glPushMatrix()
    glTranslatef(bird['x'], 1.15 + math.sin(t * 5 + bird['x']) * 0.12, bird['z'])
    dx = cell_position(bird['target'])[0] - bird['x']
    dz = cell_position(bird['target'])[1] - bird['z']
    glRotatef(math.degrees(math.atan2(-dz, dx)), 0, 1, 0)
    draw_sphere(0, 0, 0, 0.28, (0.25, 0.27, 0.35))
    draw_sphere(0.23, 0.13, 0, 0.20, (0.32, 0.34, 0.42))
    flap = math.sin(t * 11 + bird['x']) * 0.23
    draw_sphere(-0.05, flap, -0.33, 0.24, (0.15, 0.18, 0.26))
    draw_sphere(-0.05, -flap, 0.33, 0.24, (0.15, 0.18, 0.26))
    draw_box(0.46, 0.08, 0, 0.19, 0.10, 0.12, (0.95, 0.65, 0.10))
    for side in (-1, 1):
        draw_sphere(0.35, 0.20, side * 0.12, 0.065, (1, 1, 1))
        draw_sphere(0.40, 0.20, side * 0.12, 0.028, (0, 0, 0))
    glPopMatrix()


def draw_water():
    for cell in water_cells:
        x, z = cell_position(cell)
        draw_box(x, 0.005, z, 1.36, 0.018, 1.36, (0.10, 0.35, 0.63))
        draw_box(x, 0.025, z, 0.93, 0.012, 0.93, (0.17, 0.59, 0.82))


def update_objects(dt):
    global score, coins_collected, apples_collected
    for apple in apples:
        if not apple['taken'] and math.hypot(player_x - apple['x'], player_z - apple['z']) < 0.55:
            apple['taken'] = True
            if apple_sound is not None:
                apple_sound.play()
            apples_collected += 1
            score += 50 if apple['gold'] else 10
    for coin in coins:
        if not coin["taken"] and math.hypot(
            player_x - coin["x"], player_z - coin["z"]
        ) < 0.55:
            coin["taken"] = True
            if coin_sound is not None:
                coin_sound.play()
            coins_collected += 1
            score += 5

    for bird in birds:
        tx, tz = cell_position(bird['target'])
        dx, dz = tx - bird['x'], tz - bird['z']
        distance = math.hypot(dx, dz)
        step = bird['speed'] * dt
        if distance <= step:
            bird['x'], bird['z'] = tx, tz
            previous = bird['cell']
            bird['cell'] = bird['target']
            options = open_neighbors(bird['cell'])
            choices = [c for c in options if c != previous] or options
            if choices:
                bird['target'] = random.choice(choices)
        else:
            bird['x'] += dx / distance * step
            bird['z'] += dz / distance * step
        if math.hypot(player_x - bird['x'], player_z - bird['z']) < 0.55 and player_y < 0.9:
            reset_player()
    col, row = int(player_x / CELL), int(player_z / CELL)
    if (col, row) in water_cells and player_y < 0.25:
        reset_player()
    if (col, row) == FINISH_CELL:
        next_level()


def reset_player():
    global player_x, player_z, player_y, vertical_speed
    player_x, player_z = cell_position(START_CELL)
    player_y = 0
    vertical_speed = 0


def next_level():
    global level, level_time
    level += 1
    level_time = 0.0
    generate_maze()
    prepare_walls()
    glNewList(wall_list, GL_COMPILE)
    for wx, wz, length, horizontal in wall_segments:
        draw_stone_wall(wx, wz, length, horizontal)
    glEndList()
    create_objects()
    reset_player()


# Texture the coin faces using the supplied 2D artwork, with a real 3D rim.
coin_texture = None
coin_image_path = find_asset(["2d-coin.png", "2d-coin.jpg", "2d-coin.jpeg", "2d-coin.webp", "2d-coin.bmp"])
if coin_image_path:
    try:
        surface = pygame.image.load(str(coin_image_path)).convert_alpha()
        surface = pygame.transform.smoothscale(surface, (256, 256))
        coin_texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, coin_texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 256, 256, 0, GL_RGBA,
                     GL_UNSIGNED_BYTE, pygame.image.tostring(surface, "RGBA", True))
        print("Coin image loaded:", coin_image_path)
    except (pygame.error, OSError) as exc:
        print("Could not load coin texture:", exc)
else:
    print("Coin image not found; using golden 3D coin without artwork.")


def draw_coin(x, z, t):
    radius = 0.36
    half_thickness = 0.07
    sides = 32
    glPushMatrix()
    glTranslatef(x, 0.78 + 0.12 * math.sin(t * 3 + x), z)
    glRotatef(t * 95, 0, 1, 0)
    # The disc is upright in the XY plane and rotates about the vertical Y axis.
    glDisable(GL_CULL_FACE)
    glColor3f(1, 0.68, 0.05)
    glBegin(GL_QUAD_STRIP)
    for i in range(sides + 1):
        angle = i * 2 * math.pi / sides
        xx, yy = radius * math.cos(angle), radius * math.sin(angle)
        glVertex3f(xx, yy, -half_thickness)
        glVertex3f(xx, yy, half_thickness)
    glEnd()

    if coin_texture is not None:
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, coin_texture)
        glColor3f(1, 1, 1)

    # Two circular faces, with image mapped onto both sides.
    for depth, flip in ((half_thickness + 0.002, False),
                        (-half_thickness - 0.002, True)):
        glBegin(GL_TRIANGLE_FAN)
        if coin_texture is not None:
            glTexCoord2f(0.5, 0.5)
        glVertex3f(0, 0, depth)
        for i in range(sides + 1):
            angle = i * 2 * math.pi / sides
            u = 0.5 + 0.5 * math.cos(angle) * (-1 if flip else 1)
            v = 0.5 + 0.5 * math.sin(angle)
            if coin_texture is not None:
                glTexCoord2f(u, v)
            glVertex3f(radius * math.cos(angle), radius * math.sin(angle), depth)
        glEnd()

    if coin_texture is not None:
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)
    glEnable(GL_CULL_FACE)
    glPopMatrix()


# Overlay is drawn in screen coordinates, independently of the 3D camera.
hud_font = pygame.font.SysFont("consolas", 22, bold=True)
hud_texture = glGenTextures(1)
hud_last_text = None


def draw_hud():
    global hud_last_text
    remaining = sum(not c["taken"] for c in coins)
    text = (
        f"LEVEL {level}    SCORE {score}    COINS {coins_collected} "
        f"({remaining} left)    APPLES {apples_collected}    "
        f"TIME {int(level_time)//60:02d}:{int(level_time)%60:02d}"
    )
    if text != hud_last_text:
        surface = hud_font.render(text, True, (255, 255, 255))
        pixels = pygame.image.tostring(surface, "RGBA", True)
        glBindTexture(GL_TEXTURE_2D, hud_texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surface.get_width(),
                     surface.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, pixels)
        hud_last_text = text
        draw_hud.width, draw_hud.height = surface.get_size()

    w, h = draw_hud.width, draw_hud.height
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WIDTH, HEIGHT, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_CULL_FACE)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glColor4f(0.04, 0.10, 0.08, 0.82)
    glBegin(GL_QUADS)
    glVertex2f(10, 9)
    glVertex2f(min(WIDTH-10, w+35), 9)
    glVertex2f(min(WIDTH-10, w+35), 50)
    glVertex2f(10, 50)
    glEnd()

    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, hud_texture)
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex2f(20, 16)
    glTexCoord2f(1, 1); glVertex2f(20+w, 16)
    glTexCoord2f(1, 0); glVertex2f(20+w, 16+h)
    glTexCoord2f(0, 0); glVertex2f(20, 16+h)
    glEnd()
    glDisable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_objects(t):
    draw_water()
    for coin in coins:
        if not coin["taken"]:
            draw_coin(coin["x"], coin["z"], t)
    for apple in apples:
        if not apple['taken']:
            draw_apple(apple['x'], apple['z'], apple['gold'], t)
    for bird in birds:
        draw_bird(bird, t)


# ==================================================
# FIREWORKS: RIGHT-CLICK BURSTS IN THE 3D SCENE
# ==================================================

particles = []
FIREWORK_COLORS = [
    (1.0, 0.3, 0.1), (1.0, 0.9, 0.2), (0.3, 0.9, 1.0),
    (1.0, 0.4, 0.9), (0.4, 1.0, 0.3), (1.0, 1.0, 1.0)
]


def spawn_fireworks(x, z):
    # Particle positions and velocities are genuine 3D coordinates.
    for _ in range(65):
        angle = random.uniform(0, 2 * math.pi)
        upward = random.uniform(-0.3, 1.0)
        speed = random.uniform(1.4, 4.5)
        spread = math.sqrt(max(0.0, 1.0 - upward * upward))
        particles.append({
            "x": x, "y": 1.5, "z": z,
            "vx": math.cos(angle) * spread * speed,
            "vy": upward * speed + 1.0,
            "vz": math.sin(angle) * spread * speed,
            "life": random.uniform(0.75, 1.5),
            "color": random.choice(FIREWORK_COLORS)
        })


def spawn_fireworks_from_click(mouse_pos):
    # Cast a ray from the clicked pixel onto a horizontal plane above the maze.
    # This places fireworks where the user points, rather than always on the worm.
    try:
        viewport = glGetIntegerv(GL_VIEWPORT)
        model = glGetDoublev(GL_MODELVIEW_MATRIX)
        projection = glGetDoublev(GL_PROJECTION_MATRIX)
        sx, sy = mouse_pos
        win_y = int(viewport[3]) - sy
        near = gluUnProject(sx, win_y, 0.0, model, projection, viewport)
        far = gluUnProject(sx, win_y, 1.0, model, projection, viewport)
        dy = far[1] - near[1]
        if abs(dy) > 1e-6:
            ratio = (1.5 - near[1]) / dy
            if ratio > 0:
                x = near[0] + (far[0] - near[0]) * ratio
                z = near[2] + (far[2] - near[2]) * ratio
                spawn_fireworks(x, z)
                return
    except (ValueError, TypeError, ZeroDivisionError):
        pass
    spawn_fireworks(player_x, player_z)


def update_fireworks(dt):
    for p in particles[:]:
        p["life"] -= dt
        if p["life"] <= 0:
            particles.remove(p)
            continue
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["z"] += p["vz"] * dt
        p["vy"] -= 4.0 * dt


def draw_fireworks():
    if not particles:
        return
    glDisable(GL_CULL_FACE)
    glPointSize(5.0)
    glBegin(GL_POINTS)
    for p in particles:
        glColor3fv(p["color"])
        glVertex3f(p["x"], p["y"], p["z"])
    glEnd()
    glEnable(GL_CULL_FACE)


# ==================================================
# 19. CREATE THE WORLD
# ==================================================

generate_maze()
prepare_walls()
generate_decorations()
create_objects()

# Cache the static stone bricks for faster rendering.
wall_list = glGenLists(1)
glNewList(wall_list, GL_COMPILE)
for x, z, length, horizontal in wall_segments:
    draw_stone_wall(x, z, length, horizontal)
glEndList()

# ==================================================
# 19. MAIN GAME LOOP
# ==================================================

running = True
while running:
    dt = min(clock.tick(60) / 1000.0, 0.05)
    game_time += dt
    level_time += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_dragging = True
                last_mouse = event.pos
            elif event.button == 3:
                spawn_fireworks_from_click(event.pos)
            elif event.button == 4:  # Older pygame mouse wheel
                camera_distance = max(7, camera_distance * 0.88)
            elif event.button == 5:
                camera_distance = min(100, camera_distance * 1.12)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                mouse_dragging = False
        elif event.type == pygame.MOUSEMOTION and mouse_dragging:
            mx, my = event.pos
            camera_angle += (mx - last_mouse[0]) * 0.45
            camera_pitch = max(18, min(85, camera_pitch + (my - last_mouse[1]) * 0.35))
            last_mouse = event.pos
        elif event.type == pygame.MOUSEWHEEL:
            camera_distance = max(7, min(100, camera_distance * (0.87 ** event.y)))
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_c:
                follow_camera = not follow_camera
                map_camera = False
            elif event.key == pygame.K_m:
                map_camera = not map_camera
                if map_camera:
                    follow_camera = False
                else:
                    follow_camera = True
            elif event.key == pygame.K_e:
                camera_angle += 12
            elif event.key == pygame.K_p and music_path and pygame.mixer.get_init():
                music_enabled = not music_enabled
                if music_enabled:
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.pause()

    update_player(dt)
    update_objects(dt)
    update_fireworks(dt)
    pygame.display.set_caption(
        f"Worm Garden 3D | Level {level} | Score {score} | "
        f"Worm X:{player_x:.1f} Z:{player_z:.1f} | ZQSD move | "
        "Left drag: rotate | Right click: fireworks | Wheel: zoom | M: map | C: follow | P: music"
    )
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    setup_camera()
    draw_ground()
    glCallList(wall_list)
    draw_decorations()
    draw_markers()
    draw_objects(game_time)
    draw_worm()
    draw_fireworks()
    draw_hud()
    pygame.display.flip()

glDeleteLists(wall_list, 1)
glDeleteTextures([hud_texture])
if coin_texture is not None:
    glDeleteTextures([coin_texture])
if pygame.mixer.get_init():
    pygame.mixer.music.stop()
pygame.quit()
