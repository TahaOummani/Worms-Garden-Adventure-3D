
import numpy as np
import pygame


NEAR = 0.1


# 1. Clip triangles against the near plane
def clip_triangle_near(triangle, near=NEAR):

    points = [np.asarray(v, dtype=float) for v in triangle]
    visible = []

    for start, end in zip(points, points[1:] + points[:1]):

        a = start[2] >= near
        b = end[2] >= near

        if a != b:

            t = (near - start[2]) / (end[2] - start[2])

            intersection = start + t * (end - start)

            intersection[2] = near

            visible.append(intersection)

        if b:
            visible.append(end)

    return [
        (visible[0], visible[i], visible[i + 1])
        for i in range(1, len(visible) - 1)
    ]


# 2. Software renderer
class Renderer:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        # RGB framebuffer
        self.framebuffer = np.zeros(
            (height, width, 3), dtype=np.uint8
        )

        # Depth buffer
        self.zbuffer = np.full(
            (height, width), np.inf
        )

    # Reset buffers before every frame
    def clear(self, color=(25, 30, 40)):

        self.framebuffer[:] = color
        self.zbuffer.fill(np.inf)

    # 3. Project a camera-space vertex
    def project_vertex(self, vertex, projection):

        point = np.append(vertex, 1.0)

        clip = projection @ point

        ndc = clip[:2] / clip[3]

        x = (ndc[0] + 1) * self.width / 2
        y = (1 - ndc[1]) * self.height / 2

        return np.array([x, y, vertex[2]])

    # 4. Edge function
    @staticmethod
    def edge(a, b, x, y):

        return (
            (x - a[0]) * (b[1] - a[1])
            - (y - a[1]) * (b[0] - a[0])
        )

    # 5. Rasterize a triangle
    def rasterize(self, triangle, color, perspective=True):

        a, b, c = np.asarray(triangle)

        area = self.edge(a, b, c[0], c[1])

        if abs(area) < 1e-9:
            return

        # Triangle bounding rectangle
        xmin = max(0, int(np.floor(min(a[0], b[0], c[0]))))
        xmax = min(self.width - 1,
                   int(np.ceil(max(a[0], b[0], c[0]))))

        ymin = max(0, int(np.floor(min(a[1], b[1], c[1]))))
        ymax = min(self.height - 1,
                   int(np.ceil(max(a[1], b[1], c[1]))))

        if xmin > xmax or ymin > ymax:
            return

        # Generate pixel coordinates
        X, Y = np.meshgrid(
            np.arange(xmin, xmax + 1) + 0.5,
            np.arange(ymin, ymax + 1) + 0.5
        )

        # Barycentric coordinates
        wa = self.edge(b, c, X, Y) / area
        wb = self.edge(c, a, X, Y) / area
        wc = self.edge(a, b, X, Y) / area

        inside = (
            (wa >= -1e-8)
            & (wb >= -1e-8)
            & (wc >= -1e-8)
        )

        # Interpolate camera depth
        if perspective:

            inv_z = wa / a[2] + wb / b[2] + wc / c[2]

            depth = np.full_like(inv_z, np.inf)

            np.divide(
                1.0, inv_z,
                out=depth,
                where=inside & (inv_z > 0)
            )

        else:

            depth = (
                wa * a[2]
                + wb * b[2]
                + wc * c[2]
            )

        # Access the corresponding buffer regions
        zregion = self.zbuffer[
            ymin:ymax + 1, xmin:xmax + 1
        ]

        cregion = self.framebuffer[
            ymin:ymax + 1, xmin:xmax + 1
        ]

        # Only draw pixels closer to the camera
        mask = inside & (depth < zregion)

        zregion[mask] = depth[mask]
        cregion[mask] = color

    # 6. Render a complete mesh
    
    def draw_mesh(
        self, vertices, triangles,
        model, view, projection,
        colors, perspective=True
    ):

        homogeneous = np.column_stack(
            (vertices, np.ones(len(vertices)))
        )

        camera_vertices = (
            view @ model @ homogeneous.T
        ).T[:, :3]

        # Get all triangles at once
        all_triangles = camera_vertices[
            np.asarray(triangles)
        ]

        a = all_triangles[:, 0]
        b = all_triangles[:, 1]
        c = all_triangles[:, 2]

        # Vectorized normal calculation
        normals = np.cross(b - a, c - a)

        # Vectorized back-face culling
        if perspective:
            facing = np.sum(normals * (-a), axis=1)
        else:
            facing = -normals[:, 2]

        # Reject triangles completely behind the camera
        in_front = np.any(
            all_triangles[:, :, 2] >= NEAR,
            axis=1
        )

        visible_indices = np.flatnonzero(
            (facing > 0) & in_front
        )

        for i in visible_indices:

            triangle = all_triangles[i]

            # Avoid clipping when unnecessary
            if np.all(triangle[:, 2] >= NEAR):
                clipped = [triangle]
            else:
                clipped = clip_triangle_near(triangle)

            for tri in clipped:

                projected = [
                    self.project_vertex(v, projection)
                    for v in tri
                ]

                self.rasterize(
                    projected,
                    colors[i],
                    perspective
                )

    # 7. Display the framebuffer in Pygame
    def present(self, screen):

        pygame.surfarray.blit_array(
            screen,
            self.framebuffer.swapaxes(0, 1)
        )


# Numerical tests
if __name__ == "__main__":

    triangle = [
        [-0.4, 0.0, 0.05],
        [0.4, 0.0, 0.5],
        [0.0, 0.6, 0.5]
    ]

    assert len(clip_triangle_near(triangle)) == 2

    print("Near-plane clipping test PASSED")

    renderer = Renderer(100, 100)

    far = [[10, 10, 5], [80, 10, 5], [40, 80, 5]]
    near = [[10, 10, 2], [80, 10, 2], [40, 80, 2]]

    renderer.clear()

    renderer.rasterize(near, (0, 255, 0))
    renderer.rasterize(far, (255, 0, 0))

    assert np.allclose(
        renderer.framebuffer[30, 40],
        [0, 255, 0]
    )

    assert np.isclose(renderer.zbuffer[30, 40], 2)

    print("Depth buffer test PASSED")
    print("Software renderer tests PASSED")
