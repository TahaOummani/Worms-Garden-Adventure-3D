
import pygame
import numpy as np

from geometry import CUBE_VERTICES, CUBE_EDGES
from transforms import translation, rotation_y, scale

# 1. Initialize Pygame
pygame.init()

WIDTH, HEIGHT = 1100, 750

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Worm's Garden 3D - Milestone 3")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

BACKGROUND = (25, 30, 40)
WHITE = (235, 235, 235)
GREEN = (80, 220, 130)
GRID_COLOR = (65, 85, 100)


# 2. Transform a 3D point into screen coordinates
def project(point):
    x, y, z = point[:3]

    # Temporary camera distance
    z += 8.0

    focal_length = 600

    screen_x = WIDTH / 2 + focal_length * x / z
    screen_y = HEIGHT / 2 - focal_length * y / z

    return int(screen_x), int(screen_y)


# 3. Draw a ground grid
def draw_floor():
    for i in range(-5, 6):

        start = project([i, -1, -5])
        end = project([i, -1, 5])

        pygame.draw.line(
            screen, GRID_COLOR, start, end, 1
        )

        start = project([-5, -1, i])
        end = project([5, -1, i])

        pygame.draw.line(
            screen, GRID_COLOR, start, end, 1
        )


# 4. Transform and draw the cube
def draw_cube(angle):

    model = (
        translation(0, 0, 0)
        @ rotation_y(angle)
        @ scale(2, 2, 2)
    )

    projected_vertices = []

    for vertex in CUBE_VERTICES:

        homogeneous = np.append(vertex, 1.0)

        transformed = model @ homogeneous

        projected_vertices.append(
            project(transformed)
        )

    # Draw the twelve edges
    for a, b in CUBE_EDGES:

        pygame.draw.line(
            screen,
            GREEN,
            projected_vertices[a],
            projected_vertices[b],
            3
        )

    # Draw the eight vertices
    for point in projected_vertices:

        pygame.draw.circle(
            screen, WHITE, point, 5
        )


# 5. Main game loop
angle = 0.0
running = True

while running:

    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    angle += dt * 0.8

    screen.fill(BACKGROUND)

    draw_floor()
    draw_cube(angle)

    # Information overlay
    labels = [
        "M3 - 3D Wireframe Geometry",
        "NumPy + Pygame | No OpenGL",
        "8 Vertices | 12 Edges | 12 Triangles",
        f"FPS: {clock.get_fps():.1f}"
    ]

    for i, label in enumerate(labels):

        text = font.render(label, True, WHITE)

        screen.blit(text, (20, 20 + i * 30))

    pygame.display.flip()

pygame.quit()
