
import pygame
import numpy as np
import math

from geometry import CUBE_VERTICES, CUBE_EDGES
from transforms import translation, rotation_y, scale

from camera import (
    view_matrix,
    perspective_matrix,
    orthographic_matrix,
    project
)

pygame.init()

WIDTH, HEIGHT = 1100, 750

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Worm's Garden 3D - Milestone 4")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

BACKGROUND = (25, 30, 40)
WHITE = (235, 235, 235)
GREEN = (80, 220, 130)
GRID_COLOR = (65, 85, 100)

# Camera settings
yaw = 45.0
pitch = 35.0
distance = 12.0

perspective = True
angle = 0.0
target = np.array([0.0, 0.0, 0.0])


def get_camera_position():

    yaw_rad = math.radians(yaw)
    pitch_rad = math.radians(pitch)

    return target + np.array([
        distance * math.cos(pitch_rad) * math.sin(yaw_rad),
        distance * math.sin(pitch_rad),
        distance * math.cos(pitch_rad) * math.cos(yaw_rad)
    ])


def draw_edge(a, b, view, projection, color, thickness=1):

    p1 = project(a, view, projection, WIDTH, HEIGHT)
    p2 = project(b, view, projection, WIDTH, HEIGHT)

    if p1 is not None and p2 is not None:

        pygame.draw.line(
            screen, color, p1, p2, thickness
        )


def draw_floor(view, projection):

    for i in range(-5, 6):

        draw_edge(
            [i, -1, -5],
            [i, -1, 5],
            view, projection, GRID_COLOR
        )

        draw_edge(
            [-5, -1, i],
            [5, -1, i],
            view, projection, GRID_COLOR
        )


def draw_cube(view, projection):

    model = (
        translation(0, 0, 0)
        @ rotation_y(angle)
        @ scale(2, 2, 2)
    )

    vertices = []

    for vertex in CUBE_VERTICES:

        point = model @ np.append(vertex, 1.0)

        vertices.append(point[:3])

    for a, b in CUBE_EDGES:

        draw_edge(
            vertices[a],
            vertices[b],
            view, projection,
            GREEN, 3
        )

    for vertex in vertices:

        point = project(
            vertex, view, projection, WIDTH, HEIGHT
        )

        if point is not None:
            pygame.draw.circle(screen, WHITE, point, 4)


running = True

while running:

    dt = clock.tick(60) / 1000.0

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

    screen.fill(BACKGROUND)

    draw_floor(view, projection)
    draw_cube(view, projection)

    labels = [
        "M4 - Camera and Projections",
        f"Projection: {mode}",
        f"Camera: {np.round(eye, 2)}",
        "P: Toggle projection | 1/2/3: Camera presets",
        "Arrows: Orbit | +/- or Mouse Wheel: Zoom",
        f"FPS: {clock.get_fps():.1f}"
    ]

    for i, label in enumerate(labels):

        text = font.render(label, True, WHITE)

        screen.blit(text, (20, 20 + i * 28))

    pygame.display.flip()

pygame.quit()
