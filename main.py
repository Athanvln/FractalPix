"""FractalPix - menyambungkan UI, generator pola, Bresenham, dan grid piksel."""

from datetime import datetime
from pathlib import Path

import pygame

import fractal_tree
import sierpinski_carpet
import sierpinski_triangle
from pixel_grid import PixelGrid
from ui import FractalPixUI

# Grid hasil generate terakhir, dipakai lagi saat kanvas digambar ulang.
current_grid = None


def build_segments(state, cols, rows):
    """Memanggil generator sesuai pola yang dipilih, hasilnya daftar garis."""
    scale = state.pattern_scale / 100          # slider 50..150 -> 0.5..1.5
    depth = state.recursion_depth
    center = (cols / 2, rows / 2)

    if state.fractal_type == "Fractal Tree":
        return fractal_tree.generate(depth, size=scale, angle=state.branch_angle,
                                     grid_w=cols, grid_h=rows)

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
    )
    app.run()