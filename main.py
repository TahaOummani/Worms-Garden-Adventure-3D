
import pygame
import numpy as np
import math

from geometry import CUBE_VERTICES, CUBE_TRIANGLES
from transforms import CELL
from maze import ( generate_maze, build_wall_models, build_maze_mesh)

from camera import (
    view_matrix,
    perspective_matrix,
    orthographic_matrix
)

from renderer import Renderer
from assets import load_texture
from lighting import shade_mesh
from worm import Worm
from hazards import Hazards
from collectibles import Collectibles
from maze import build_wall_boxes
from birds import Birds
from flags import draw_flag
from extensions import apply_fog, draw_minimap
from particles import Particles


pygame.init()

# Background music
try:
    pygame.mixer.music.load("assets/MazeSound.mp3")
    pygame.mixer.music.set_volume(0.25)
    pygame.mixer.music.play(-1)
except pygame.error as error:
    print("Background music unavailable:", error)


WIDTH, HEIGHT = 800, 550

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(
    "Worm's Garden Adventure 3D - Milestone 10"
)

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 16)

RENDER_WIDTH = 400      
RENDER_HEIGHT = 275

renderer = Renderer(RENDER_WIDTH, RENDER_HEIGHT)

render_surface = pygame.Surface(
    (RENDER_WIDTH, RENDER_HEIGHT)
)

WHITE = (235, 235, 235)
BACKGROUND = (135, 194, 237)

# 1. Maze settings
# Progressive level difficulty
LEVEL_SIZES = {
    1: (9, 7),
    2: (13, 9),
    3: (17, 11),
    4: (21, 13),
    5: (23, 15)
}
# Lakes, apples, coins, birds
LEVEL_DIFFICULTY = {
    1: (6, 6, 15, 3),
    2: (7, 7, 18, 3),
    3: (8, 8, 22, 4),
    4: (10, 10, 26, 5),
    5: (12, 12, 30, 6)
}

lake_count, apple_count, coin_count, bird_count = LEVEL_DIFFICULTY[1]

COLS, ROWS = LEVEL_SIZES[1]

maze = generate_maze(COLS, ROWS, seed=42)
wall_models = build_wall_models(maze)
maze_vertices, maze_triangles = build_maze_mesh(maze)
# Player and collision geometry
worm = Worm(ROWS)
hazards = Hazards(COLS, ROWS, lake_count)

collectibles = Collectibles(
    COLS, ROWS, hazards, apple_count, coin_count
)
deaths = 0
particles = Particles()
collision_walls = build_wall_boxes(maze)

follow_camera = True

MAZE_WIDTH = COLS * CELL
MAZE_DEPTH = ROWS * CELL
birds = Birds(MAZE_WIDTH, MAZE_DEPTH, bird_count)

# 2. Camera settings
target = np.array([
    MAZE_WIDTH / 2,
    0.5,
    MAZE_DEPTH / 2
])

yaw = 45.0
pitch = 55.0
distance = max(MAZE_WIDTH, MAZE_DEPTH) * 1.6

perspective = True

# Temporary wall colors
WALL_COLORS = np.repeat([
    (145, 140, 125),
    (160, 155, 140),
    (100, 100, 90),
    (195, 190, 175),
    (130, 125, 115),
    (155, 150, 135)
], 2, axis=0)

# 3. Ground geometry
FLOOR_VERTICES = np.array([
    [0, 0, 0],
    [MAZE_WIDTH, 0, 0],
    [MAZE_WIDTH, 0, MAZE_DEPTH],
    [0, 0, MAZE_DEPTH]
], dtype=float)

FLOOR_TRIANGLES = np.array([
    [0, 2, 1],
    [0, 3, 2]
])

FLOOR_COLORS = [
    (65, 130, 55),
    (65, 130, 55)
]
# Precompute lighting for static geometry
STONE_TEXTURE = load_texture("stone.png")
GRASS_TEXTURE = load_texture("grass.png")

SHADED_WALL_COLORS = shade_mesh(
    maze_vertices,
    maze_triangles,
    #np.full((len(maze_triangles), 3), 255)
    np.tile([255, 0, 0], (len(maze_triangles), 1))
)

SHADED_FLOOR_COLORS = shade_mesh(
    FLOOR_VERTICES,
    FLOOR_TRIANGLES,
    np.full((len(FLOOR_TRIANGLES), 3), 255)
)


def get_camera_position():

    yaw_rad = math.radians(yaw)
    pitch_rad = math.radians(pitch)

    return target + np.array([
        distance * math.cos(pitch_rad) * math.sin(yaw_rad),
        distance * math.sin(pitch_rad),
        distance * math.cos(pitch_rad) * math.cos(yaw_rad)
    ])

distance = 7.0
running = True
start_time = pygame.time.get_ticks()
level = 1
MAX_LEVELS = 5
game_won = False

finish_position = np.array([
    (COLS - 0.5) * CELL,
    0.32,
    (ROWS // 2 + 0.5) * CELL
])
start_position = np.array([
    CELL / 2,
    0,
    (ROWS // 2 + 0.5) * CELL
])
fog_enabled = False
minimap_enabled = True

hud_enabled = True
while running:

    dt = clock.tick(60) / 1000.0

    # 4. Handle input
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h:
                hud_enabled = not hud_enabled
                print("HUD:", hud_enabled)
            if event.key == pygame.K_g:
                fog_enabled = not fog_enabled
            
            if event.key == pygame.K_m:
                minimap_enabled = not minimap_enabled

            if event.key == pygame.K_b:
                if pygame.mixer.get_init():
                    if pygame.mixer.music.get_volume() > 0:
                        pygame.mixer.music.set_volume(0)
                    else:
                        pygame.mixer.music.set_volume(0.25)



            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_SPACE:
                worm.jump()

            if event.key == pygame.K_p:
                perspective = not perspective
            if event.key == pygame.K_c:
                follow_camera = not follow_camera

                if follow_camera:
                    distance = 7.0
                    pitch = 55.0
                else:
                    distance = max(
                        MAZE_WIDTH, MAZE_DEPTH
                    ) * 1.6

            if event.key == pygame.K_1:
                yaw = 45
                pitch = 55
                distance = max(MAZE_WIDTH, MAZE_DEPTH) * 1.6

            if event.key == pygame.K_2:
                yaw = 90
                pitch = 15

            if event.key == pygame.K_3:
                yaw = 0
                pitch = 85

        if event.type == pygame.MOUSEWHEEL:
            distance -= event.y * 1.5

    keys = pygame.key.get_pressed()

    # Worm movement
    
    
    # Camera-relative worm movement (AZERTY + QWERTY)
    yaw_rad = math.radians(yaw)

    forward = np.array([
        -math.sin(yaw_rad),
        0.0,
        -math.cos(yaw_rad)
    ])

    right = np.array([
        -math.cos(yaw_rad),
        0.0,
        math.sin(yaw_rad)
    ])

    direction = np.zeros(3, dtype=float)

    if keys[pygame.K_z] or keys[pygame.K_w]:
        direction += forward

    if keys[pygame.K_s]:
        direction -= forward

    if keys[pygame.K_q] or keys[pygame.K_a]:
        direction -= right

    if keys[pygame.K_d]:
        direction += right

    
    
    if not game_won:

        worm.update(
            direction,
            dt,
            collision_walls
        )
         # Prevent the worm from leaving the garden
    worm.position[0] = np.clip(
        worm.position[0], 0.32, MAZE_WIDTH - 0.32
    )

    worm.position[2] = np.clip(
        worm.position[2], 0.32, MAZE_DEPTH - 0.32
    )

        # Water hazard collision
    if hazards.collision(worm):

            deaths += 1
            worm = Worm(ROWS)

            # Collect apples and coins
    old_apples = collectibles.collected
    old_coins = collectibles.coins_collected

    collectibles.update(worm)

    # Red particles for apples
    if collectibles.collected > old_apples:
        particles.emit(
            worm.position,
            (255, 40, 40)
        )

    # Golden particles for coins
    if collectibles.coins_collected > old_coins:
        particles.emit(
            worm.position,
            (255, 215, 0)
        )

    particles.update(dt)

    
    # Check level completion
    if not game_won:

        distance_to_finish = np.linalg.norm(
            worm.position[[0, 2]]
            - finish_position[[0, 2]]
        )

        if (
            collectibles.collected >= 4
            and distance_to_finish < 0.8
        ):

            if level >= MAX_LEVELS:

                game_won = True

            else:

                # Preserve accumulated score
                previous_score = collectibles.score

                level += 1
                lake_count, apple_count, coin_count, bird_count = LEVEL_DIFFICULTY[level]
                # Increase maze difficulty
                COLS, ROWS = LEVEL_SIZES[level]

                MAZE_WIDTH = COLS * CELL
                MAZE_DEPTH = ROWS * CELL

                # Rebuild ground geometry
                FLOOR_VERTICES = np.array([
                    [0, 0, 0],
                    [MAZE_WIDTH, 0, 0],
                    [MAZE_WIDTH, 0, MAZE_DEPTH],
                    [0, 0, MAZE_DEPTH]
                ], dtype=float)

                SHADED_FLOOR_COLORS = shade_mesh(
                    FLOOR_VERTICES,
                    FLOOR_TRIANGLES,
                    np.full((len(FLOOR_TRIANGLES), 3), 255)
                )

                # Update entrance and exit positions
                start_position = np.array([
                    CELL / 2,
                    0,
                    (ROWS // 2 + 0.5) * CELL
                ])

                finish_position = np.array([
                    (COLS - 0.5) * CELL,
                    0.32,
                    (ROWS // 2 + 0.5) * CELL
                ])

                particles = Particles()


                # Generate a new maze
                maze = generate_maze(
                    COLS, ROWS, seed=42 + level - 1
                )

                wall_models = build_wall_models(maze)

                maze_vertices, maze_triangles = (
                    build_maze_mesh(maze)
                )

                collision_walls = build_wall_boxes(maze)

                # Recalculate wall lighting
                SHADED_WALL_COLORS = shade_mesh(
                    maze_vertices,
                    maze_triangles,
                    np.tile([255, 0, 0], (len(maze_triangles), 1))
                )

                
                # Reset player and game objects
                worm = Worm(ROWS)

                hazards = Hazards(
                    COLS, ROWS, lake_count
                )

                collectibles = Collectibles(
                    COLS, ROWS, hazards,
                    apple_count, coin_count
                )

                collectibles.score = previous_score

                birds = Birds(
                    MAZE_WIDTH, MAZE_DEPTH, bird_count
                )



    if keys[pygame.K_RIGHT]:
        yaw += 80 * dt

    if keys[pygame.K_UP]:
        pitch += 60 * dt

    if keys[pygame.K_DOWN]:
        pitch -= 60 * dt

    if keys[pygame.K_EQUALS] or keys[pygame.K_KP_PLUS]:
        distance -= 8 * dt

    if keys[pygame.K_MINUS] or keys[pygame.K_KP_MINUS]:
        distance += 8 * dt

    pitch = max(5, min(85, pitch))

    distance = max(
        4,
        min(max(MAZE_WIDTH, MAZE_DEPTH) * 3, distance)
    )

    # 5. Camera and projection
    
    # 5. Camera and projection
    if follow_camera:

        target = worm.position.copy()
        target[1] = 0.5

    else:

        target = np.array([
            MAZE_WIDTH / 2,
            0.5,
            MAZE_DEPTH / 2
        ])

    eye = get_camera_position()


    view = view_matrix(eye, target)

    if perspective:

        projection = perspective_matrix(WIDTH / HEIGHT)
        mode = "Perspective"

    else:

        projection = orthographic_matrix(
            WIDTH / HEIGHT,
            distance * math.tan(math.radians(35))
        )

        mode = "Orthographic"

    # 6. Clear buffers
    renderer.clear(BACKGROUND)

   
    # 7. Render textured ground
    renderer.draw_mesh(
        FLOOR_VERTICES,
        FLOOR_TRIANGLES,
        np.eye(4),
        view,
        projection,
        SHADED_FLOOR_COLORS,
        perspective,
        texture=GRASS_TEXTURE
    )

    # 8. Render textured maze walls
    renderer.draw_mesh(
        maze_vertices,
        maze_triangles,
        np.eye(4),
        view,
        projection,
        SHADED_WALL_COLORS,
        perspective,
        texture=STONE_TEXTURE
    )

    
    # Render animated water hazards
    hazards.draw(
        renderer,
        view,
        projection,
        perspective,
        pygame.time.get_ticks() / 1000.0
    )

        # Render rotating apples
    collectibles.draw(
        renderer,
        view,
        projection,
        perspective,
        pygame.time.get_ticks() / 1000.0
    )

    # Render the player
    worm.draw(
        renderer,
        view,
        projection,
        perspective
    )
    birds.draw(
        renderer,
        view,
        projection,
        perspective,
        pygame.time.get_ticks() / 1000.0
    )

    # Blue starting flag
    draw_flag(
        renderer,
        view,
        projection,
        perspective,
        start_position,
        (30, 100, 255),
        pygame.time.get_ticks() / 1000.0
    )

    # Red finishing flag
    draw_flag(
        renderer,
        view,
        projection,
        perspective,
        finish_position,
        (255, 40, 40),
        pygame.time.get_ticks() / 1000.0
    )
        # Render animated collection particles
    particles.draw(
        renderer,
        view,
        projection,
        perspective
    )



    # 9. Display framebuffer
    if fog_enabled:
        apply_fog(renderer, BACKGROUND)
    renderer.present(render_surface)

    pygame.transform.scale(
        render_surface,
        (WIDTH, HEIGHT),
        screen
    )

    # 10. HUD
    labels = [
        "M10 - Collectibles and Gameplay",
        "NumPy Software Renderer | No OpenGL",
        f"Apples: {collectibles.collected}/4 required",
        f"Coins: {collectibles.coins_collected}/{coin_count}",
        f"Score: {collectibles.score}",
        f"Time: {(pygame.time.get_ticks() - start_time) / 1000:.1f}s",
        f"Birds: {len(birds.birds)}",
        f"G: Fog {'ON' if fog_enabled else 'OFF'}",
        f"Level: {level}/{MAX_LEVELS}",
        "Goal: Collect 4 apples and reach exit",
        f"Deaths: {deaths}",
        f"Position: {np.round(worm.position, 2)}",
        f"Projection: {mode}",
        f"Camera: {'Follow' if follow_camera else 'Orbit'}",
        "ZQSD / WASD: Move worm",
        "SPACE: Jump over water",
        "C: Camera mode | P: Projection",
        "Arrows: Orbit | +/-: Zoom",
        "H: Hide/Show HUD",
        f"FPS: {clock.get_fps():.1f}"
    ]

    if hud_enabled:
        overlay = pygame.Surface(
            (400, len(labels) * 19 + 20),
            pygame.SRCALPHA
        )
        overlay.fill((20, 25, 30, 150))
        screen.blit(overlay, (10, 10))

        for i, label in enumerate(labels):
            text = font.render(label, True, WHITE)
            screen.blit(text, (20, 20 + i * 19))




    # Victory screen
    if game_won:

        victory_overlay = pygame.Surface(
            (WIDTH, HEIGHT), pygame.SRCALPHA
        )

        victory_overlay.fill((0, 0, 0, 190))
        screen.blit(victory_overlay, (0, 0))

        big_font = pygame.font.SysFont(
            "Arial", 48, bold=True
        )

        messages = [
            ("YOU WIN!", big_font, (255, 215, 0)),
            ("All 5 levels completed!", font, WHITE),
            (f"Final score: {collectibles.score}", font, WHITE),
            (f"Total deaths: {deaths}", font, WHITE),
            ("Press ESC to exit", font, WHITE)
        ]

        for i, (message, fnt, color) in enumerate(messages):

            text = fnt.render(message, True, color)

            rect = text.get_rect(
                center=(
                    WIDTH // 2,
                    HEIGHT // 2 - 100 + i * 50
                )
            )

            screen.blit(text, rect)
    if minimap_enabled:
        draw_minimap(screen, maze, worm, CELL)
    pygame.display.flip()

pygame.quit()
