"""FractalPix - menyambungkan UI, generator pola, Bresenham, dan grid piksel."""

from datetime import datetime
from functools import lru_cache
import math
from pathlib import Path

import pygame

import fractal_tree
import sierpinski_carpet
import sierpinski_triangle
from pixel_grid import PixelGrid
from ui import FractalPixUI

# Grid hasil generate terakhir, dipakai lagi saat kanvas digambar ulang.
current_grid = None
SAFE_MARGIN = 2


@lru_cache(maxsize=256)
def _tree_geometry(depth, branch_angle, cols, rows):
    segments = tuple(
        fractal_tree.generate(
            depth,
            size=1.0,
            angle=branch_angle,
            grid_w=cols,
            grid_h=rows,
        )
    )
    points = [point for segment in segments for point in segment]
    if not points:
        return segments, (cols / 2, rows / 2), 0.0, 0.0

    min_x = min(point[0] for point in points)
    max_x = max(point[0] for point in points)
    min_y = min(point[1] for point in points)
    max_y = max(point[1] for point in points)
    return segments, ((min_x + max_x) / 2, (min_y + max_y) / 2), max_x - min_x, max_y - min_y


@lru_cache(maxsize=256)
def max_safe_pattern_scale(fractal_type, depth, branch_angle, cols, rows):
    """Return the largest slider percentage that leaves a small grid margin."""
    if cols <= SAFE_MARGIN * 2 or rows <= SAFE_MARGIN * 2:
        return 1

    center = (cols / 2, rows / 2)
    if fractal_type == "Fractal Tree":
        segments, _, width, height = _tree_geometry(depth, branch_angle, cols, rows)
        if not segments:
            return 150
        available_width = cols - 1 - SAFE_MARGIN * 2
        available_height = rows - 1 - SAFE_MARGIN * 2
        factors = [1.5]
        if width:
            factors.append(available_width / width)
        if height:
            factors.append(available_height / height)
        return max(1, min(150, math.floor(min(factors) * 100)))
    else:
        size = min(cols, rows) * 0.8
        if fractal_type == "Sierpinski Triangle":
            segments = sierpinski_triangle.generate(depth, size, center)
        else:
            segments = sierpinski_carpet.generate(depth, size, center)

    if not segments:
        return 150

    bounds = (
        SAFE_MARGIN,
        SAFE_MARGIN,
        cols - 1 - SAFE_MARGIN,
        rows - 1 - SAFE_MARGIN,
    )
    anchor = center
    max_factor = 1.5
    for (x0, y0), (x1, y1) in segments:
        for x, y in ((x0, y0), (x1, y1)):
            dx = x - anchor[0]
            dy = y - anchor[1]
            if dx > 0:
                max_factor = min(max_factor, (bounds[2] - anchor[0]) / dx)
            elif dx < 0:
                max_factor = min(max_factor, (anchor[0] - bounds[0]) / -dx)
            if dy > 0:
                max_factor = min(max_factor, (bounds[3] - anchor[1]) / dy)
            elif dy < 0:
                max_factor = min(max_factor, (anchor[1] - bounds[1]) / -dy)

    return max(1, min(150, math.floor(max_factor * 100)))


def build_segments(state, cols, rows):
    """Memanggil generator sesuai pola yang dipilih, hasilnya daftar garis."""
    scale = state.pattern_scale / 100          # slider 50..150 -> 0.5..1.5
    depth = state.recursion_depth
    center = (cols / 2, rows / 2)

    if state.fractal_type == "Fractal Tree":
        segments, center, _, _ = _tree_geometry(
            depth, state.branch_angle, cols, rows
        )
        target = ((cols - 1) / 2, (rows - 1) / 2)
        return [
            (
                (
                    target[0] + (x0 - center[0]) * scale,
                    target[1] + (y0 - center[1]) * scale,
                ),
                (
                    target[0] + (x1 - center[0]) * scale,
                    target[1] + (y1 - center[1]) * scale,
                ),
            )
            for (x0, y0), (x1, y1) in segments
        ]

    # Triangle dan Carpet: ukuran dasar 80% dari sisi grid terpendek.
    size = min(cols, rows) * 0.8 * scale
    if state.fractal_type == "Sierpinski Triangle":
        return sierpinski_triangle.generate(depth, size, center)
    return sierpinski_carpet.generate(depth, size, center)


def on_generate(state, canvas_rect):
    """Dipanggil UI saat tombol GENERATE POLA diklik. Mengembalikan jumlah garis."""
    global current_grid
    cols, rows = state.grid_cols, state.grid_rows

    current_grid = PixelGrid(cols, rows, state.bg_color)
    segments = build_segments(state, cols, rows)

    # Bulatkan koordinat pecahan, lalu rasterisasi tiap garis dengan Bresenham.
    for (x0, y0), (x1, y1) in segments:
        current_grid.draw_line(round(x0), round(y0), round(x1), round(y1),
                               state.pattern_color)
    return len(segments)


def on_draw_canvas(screen, canvas_rect, state):
    """Dipanggil UI setiap frame untuk menggambar grid ke area kanvas."""
    if current_grid is not None:
        current_grid.render(screen, canvas_rect.x, canvas_rect.y, state.pixel_size)


def on_export_png(surface, state):
    """Dipanggil UI saat Export PNG diklik. Mengembalikan lokasi file."""
    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)
    name = state.fractal_type.lower().replace(" ", "_")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = out_dir / f"fractalpix_{name}_d{state.recursion_depth}_{stamp}.png"
    pygame.image.save(surface, str(target))
    return str(target)


if __name__ == "__main__":
    app = FractalPixUI(
        on_generate=on_generate,
        on_draw_canvas=on_draw_canvas,
        on_export_png=on_export_png,
        on_max_pattern_scale=lambda state: max_safe_pattern_scale(
            state.fractal_type,
            state.recursion_depth,
            state.branch_angle,
            state.grid_cols,
            state.grid_rows,
        ),
    )
    app.run()