import pygame
from bresenham import bresenham_line

Color = tuple[int, int, int]


class PixelGrid:
    def __init__(
        self,
        width: int = 160,
        height: int = 120,
        bg_color: Color = (245, 245, 245),
    ) -> None:
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.grid = [[bg_color for _ in range(width)] for _ in range(height)]

    def clear(self, bg_color: Color | None = None) -> None:
        if bg_color is not None:
            self.bg_color = bg_color
        self.grid = [
            [self.bg_color for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def set_pixel(self, x: int, y: int, color: Color) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y][x] = color

    def draw_line(
        self, x0: int, y0: int, x1: int, y1: int, color: Color
    ) -> None:
        for px, py in bresenham_line(x0, y0, x1, y1):
            self.set_pixel(px, py, color)

    def render(
        self,
        target_surface: pygame.Surface,
        offset_x: int = 0,
        offset_y: int = 0,
        pixel_size: int = 5,
    ) -> None:
        target_surface.fill(
            self.bg_color,
            (offset_x, offset_y, self.width * pixel_size, self.height * pixel_size),
        )
        for y in range(self.height):
            row = self.grid[y]
            for x in range(self.width):
                color = row[x]
                if color != self.bg_color:
                    rect = (
                        offset_x + x * pixel_size,
                        offset_y + y * pixel_size,
                        pixel_size,
                        pixel_size,
                    )
                    target_surface.fill(color, rect)

    def create_export_surface(self, pixel_size: int = 5) -> pygame.Surface:
        canvas_surface = pygame.Surface((self.width * pixel_size, self.height * pixel_size))
        self.render(canvas_surface, offset_x=0, offset_y=0, pixel_size=pixel_size)
        return canvas_surface