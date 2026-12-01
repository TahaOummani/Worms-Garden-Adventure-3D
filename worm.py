
import numpy as np
import math

from transforms import CELL, translation, scale
from physics import move_player
#from geometry import CUBE_VERTICES, CUBE_TRIANGLES


def create_sphere(stacks=6, slices=8):

    vertices = []
    triangles = []

    for i in range(stacks + 1):

        theta = math.pi * i / stacks

        for j in range(slices):

            phi = 2 * math.pi * j / slices

            vertices.append([
                math.sin(theta) * math.cos(phi),
                math.cos(theta),
                math.sin(theta) * math.sin(phi)
            ])

    for i in range(stacks):

        for j in range(slices):

            a = i * slices + j
            b = i * slices + (j + 1) % slices
            c = a + slices
            d = b + slices

            if i > 0:
                triangles.append([a, b, c])

            if i < stacks - 1:
                triangles.append([b, d, c])

    vertices = np.asarray(vertices, dtype=float)
    triangles = np.asarray(triangles, dtype=int)

    # Ensure outward-facing normals
    for i, face in enumerate(triangles):

        a, b, c = vertices[face]

        normal = np.cross(b - a, c - a)

        if np.dot(normal, (a + b + c) / 3) < 0:
            triangles[i] = face[::-1]

    return vertices, triangles


SPHERE_VERTICES, SPHERE_TRIANGLES = create_sphere()


class Worm:

    def __init__(self, rows):

        self.radius = 0.32
        self.speed = 3.5
        self.vertical_velocity = 0.0
        self.gravity = 9.81
        self.jump_speed = 5.0
        self.grounded = True

        self.position = np.array([
            CELL / 2,
            self.radius,
            (rows // 2 + 0.5) * CELL
        ], dtype=float)

        self.segments = [
            self.position.copy()
            for _ in range(5)
        ]
    
    def jump(self):

        if self.grounded:

            self.vertical_velocity = self.jump_speed
            self.grounded = False


    def update(self, direction, dt, walls):

        dt = min(dt, 0.1)

        length = np.linalg.norm(direction)

        if length > 0:

            direction = direction / length

            movement = direction * self.speed * dt

            steps = max(
                1,
                int(np.ceil(
                    np.linalg.norm(movement) / 0.1
                ))
            )

            for _ in range(steps):

                self.position = move_player(
                    self.position,
                    movement / steps,
                    self.radius,
                    walls
                )
        
        # Gravity and vertical movement
        if not self.grounded:

            self.vertical_velocity -= self.gravity * dt

            self.position[1] += (
                self.vertical_velocity * dt
            )

            if self.position[1] <= self.radius:

                self.position[1] = self.radius
                self.vertical_velocity = 0.0
                self.grounded = True

        # Body segments follow the head
        previous = self.position

        for segment in self.segments:

            delta = previous - segment
            distance = np.linalg.norm(delta)

            if distance > 0.42:

                segment += delta * (
                    (distance - 0.42) / distance
                )

            previous = segment

    def draw(self, renderer, view, projection,
             perspective):

        positions = [self.position] + self.segments

        for i, position in enumerate(positions):

            radius = 0.32 if i == 0 else 0.26

            model = (
                translation(*position)
                @ scale(radius, radius, radius)
            )

            color = (
                #(110, 230, 65)
                (255, 255, 0)
                if i == 0
                else (55, 175, 40)
            )

            colors = np.tile(
                color,
                (len(SPHERE_TRIANGLES), 1)
            )

            renderer.draw_mesh(
                SPHERE_VERTICES,
                SPHERE_TRIANGLES,
                model,
                view,
                projection,
                colors,
                perspective
            )
            #renderer.draw_mesh(
            #CUBE_VERTICES,
            #CUBE_TRIANGLES,
            #model,
            #view,
            #projection,
            #np.tile(colors[0], (len(CUBE_TRIANGLES), 1)),
            #perspective
            #)