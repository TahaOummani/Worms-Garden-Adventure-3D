
import numpy as np
import pygame


# Extension 1: Distance-based fog
def apply_fog(renderer, color, density=0.045):

    depth = renderer.zbuffer
    visible = np.isfinite(depth)

    if not np.any(visible):
        return

    # Exponential distance-based fog
    factor = 1.0 - np.exp(
        -density * depth[visible]
    )

    factor = factor[:, None]

    original = renderer.framebuffer[visible]
    fog_color = np.array(color)

    renderer.framebuffer[visible] = (
        original * (1 - factor)
        + fog_color * factor
    ).astype(np.uint8)


# Extension 2: Interactive minimap
def draw_minimap(screen, maze, worm, cell_size):

    rows = len(maze)
    cols = len(maze[0])

    size = 9
    padding = 10

    width = cols * size
    height = rows * size

    minimap = pygame.Surface(
        (width + 20, height + 40),
        pygame.SRCALPHA
    )

    minimap.fill((20, 30, 25, 220))

    # Draw maze walls
    for row in range(rows):
        for col in range(cols):

            x = padding + col * size
            y = 30 + row * size

            walls = maze[row][col]["walls"]

            color = (190, 190, 190)

            if walls["N"]:
                pygame.draw.line(
                    minimap, color,
                    (x, y), (x + size, y)
                )

            if walls["S"]:
                pygame.draw.line(
                    minimap, color,
                    (x, y + size), (x + size, y + size)
                )

            if walls["W"]:
                pygame.draw.line(
                    minimap, color,
                    (x, y), (x, y + size)
                )

            if walls["E"]:
                pygame.draw.line(
                    minimap, color,
                    (x + size, y), (x + size, y + size)
                )

    # Blue entrance
    pygame.draw.circle(
        minimap, (40, 130, 255),
        (padding + size // 2,
         30 + (rows // 2) * size + size // 2),
        4
    )

    # Red exit
    pygame.draw.circle(
        minimap, (255, 50, 50),
        (padding + width - size // 2,
         30 + (rows // 2) * size + size // 2),
        4
    )

    # Live worm position
    px = int(padding + worm.position[0] / cell_size * size)
    py = int(30 + worm.position[2] / cell_size * size)

    pygame.draw.circle(
        minimap, (100, 255, 30),
        (px, py), 4
    )

    # Minimap title
    font = pygame.font.Font(None, 22)

    minimap.blit(
        font.render("GARDEN MAP", True, (255, 255, 255)),
        (10, 7)
    )

    # Display in the top-right corner
    screen.blit(
        minimap,
        (screen.get_width() - minimap.get_width() - 10, 10)
    )
