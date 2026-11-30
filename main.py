
import pygame
import numpy as np
import math

from geometry import CUBE_VERTICES, CUBE_TRIANGLES
from transforms import translation, rotation_y, scale

from camera import (
    view_matrix,
    perspective_matrix,
    orthographic_matrix
)

from renderer import Renderer

pygame.init()

WIDTH, HEIGHT = 1100, 750

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Worm's Garden 3D - Milestone 5")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

renderer = Renderer(WIDTH, HEIGHT)

WHITE = (235, 235, 235)

# Camera settings
yaw = 45.0
pitch = 35.0
distance = 12.0

perspective = True
angle = 0.0

target = np.array([0.0, 0.0, 0.0])

# Different colors for the six cube faces
CUBE_COLORS = np.repeat([
    (45, 130, 75),
    (65, 180, 95),
    (35, 100, 55),
    (130, 225, 155),
    (50, 150, 85),
    (80, 200, 110)
], 2, axis=0)

# Ground geometry
FLOOR_VERTICES = np.array([
    [-5, -1, -5],
    [ 5, -1, -5],
    [ 5, -1,  5],
    [-5, -1,  5]
], dtype=float)

FLOOR_TRIANGLES = np.array([
    [0, 2, 1],
    [0, 3, 2]
])

FLOOR_COLORS = [
    (80, 100, 85),
    (80, 100, 85)
]


def get_camera_position():

    yaw_rad = math.radians(yaw)
    pitch_rad = math.radians(pitch)

    return target + np.array([
        distance * math.cos(pitch_rad) * math.sin(yaw_rad),
        distance * math.sin(pitch_rad),
        distance * math.cos(pitch_rad) * math.cos(yaw_rad)
    ])


running = True

while running:

    dt = clock.tick(60) / 1000.0

    # 1. Handle input
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_p:
                perspective = not perspective

            if event.key == pygame.K_1:
                yaw, pitch, distance = 45, 55, 14

            if event.key == pygame.K_2:
                yaw, pitch, distance = 90, 10, 12

            if event.key == pygame.K_3:
                yaw, pitch, distance = 180, 25, 7

        if event.type == pygame.MOUSEWHEEL:
            distance -= event.y

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        yaw -= 80 * dt

    if keys[pygame.K_RIGHT]:
        yaw += 80 * dt

    if keys[pygame.K_UP]:
        pitch += 60 * dt

    if keys[pygame.K_DOWN]:
        pitch -= 60 * dt

    if keys[pygame.K_EQUALS] or keys[pygame.K_KP_PLUS]:
        distance -= 5 * dt

    if keys[pygame.K_MINUS] or keys[pygame.K_KP_MINUS]:
        distance += 5 * dt

    pitch = max(5, min(85, pitch))
    distance = max(4, min(30, distance))

    angle += dt * 0.5

    # 2. Camera and projection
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

    # 3. Clear framebuffer and Z-buffer
    renderer.clear()

    # 4. Render rotating green cube
    cube_model = (
        translation(0, 0, 0)
        @ rotation_y(angle)
        @ scale(2, 2, 2)
    )

    renderer.draw_mesh(
        CUBE_VERTICES,
        CUBE_TRIANGLES,
        cube_model,
        view,
        projection,
        CUBE_COLORS,
        perspective
    )

    # 5. Render a second cube to test occlusion
    second_model = (
        translation(1.5, 0.1, 1.5)
        @ scale(2, 2, 2)
    )

    second_colors = [(190, 110, 65)] * 12

    renderer.draw_mesh(
        CUBE_VERTICES,
        CUBE_TRIANGLES,
        second_model,
        view,
        projection,
        second_colors,
        perspective
    )

    # 6. Render the floor
    renderer.draw_mesh(
        FLOOR_VERTICES,
        FLOOR_TRIANGLES,
        np.eye(4),
        view,
        projection,
        FLOOR_COLORS,
        perspective
    )

    # 7. Display rendered pixels
    renderer.present(screen)

    # 8. Draw HUD
    labels = [
        "M5 - Solid Surfaces and Depth Buffer",
        "NumPy Software Renderer | No OpenGL",
        f"Projection: {mode}",
        f"Camera: {np.round(eye, 2)}",
        "P: Projection | 1/2/3: Camera presets",
        "Arrows: Orbit | +/-: Zoom",
        f"FPS: {clock.get_fps():.1f}"
    ]

    for i, label in enumerate(labels):

        text = font.render(label, True, WHITE)

        screen.blit(text, (20, 20 + i * 28))

    pygame.display.flip()

pygame.quit()
