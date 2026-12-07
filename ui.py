from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import random
import time
from typing import Callable

import pygame

from formula_popup import FormulaPopup


FRACTAL_TYPES = [
    "Fractal Tree",
    "Sierpinski Triangle",
    "Sierpinski Carpet",
]


def clamp_byte(val: int) -> int:
    return max(0, min(255, int(val)))


def parse_hex_color(text: str) -> tuple[int, int, int] | None:
    s = text.strip().lstrip("#")
    if len(s) == 3 and all(c in "0123456789abcdefABCDEF" for c in s):
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or not all(c in "0123456789abcdefABCDEF" for c in s):
        return None
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = (clamp_byte(rgb[0]), clamp_byte(rgb[1]), clamp_byte(rgb[2]))
    return f"#{r:02X}{g:02X}{b:02X}"


def hsv_to_rgb(h: float, s: float, v: float) -> tuple[int, int, int]:
    h = h % 360.0
    s = max(0.0, min(1.0, s))
    v = max(0.0, min(1.0, v))

    c = v * s
    x = c * (1.0 - abs((h / 60.0) % 2.0 - 1.0))
    m = v - c

    if 0 <= h < 60:
        rp, gp, bp = c, x, 0.0
    elif 60 <= h < 120:
        rp, gp, bp = x, c, 0.0
    elif 120 <= h < 180:
        rp, gp, bp = 0.0, c, x
    elif 180 <= h < 240:
        rp, gp, bp = 0.0, x, c
    elif 240 <= h < 300:
        rp, gp, bp = x, 0.0, c
    else:
        rp, gp, bp = c, 0.0, x

    return (
        clamp_byte(round((rp + m) * 255)),
        clamp_byte(round((gp + m) * 255)),
        clamp_byte(round((bp + m) * 255)),
    )


@dataclass
class FractalUIState:
    fractal_type: str = "Fractal Tree"
    recursion_depth: int = 5
    pattern_scale: int = 120
    branch_angle: int = 30
    pixel_size: int = 5

    pattern_color: tuple[int, int, int] = (0, 255, 0)
    bg_color: tuple[int, int, int] = (26, 26, 26)
    pattern_hex: str = "#00FF00"
    bg_hex: str = "#1A1A1A"

    has_generated: bool = False
    line_count: int = 0
    grid_cols: int = 160
    grid_rows: int = 120
    render_ms: float = 0.0
    status_text: str = "Siap - atur parameter & warna, lalu klik [GENERATE POLA]"

    def is_branch_angle_enabled(self) -> bool:
        return self.fractal_type == "Fractal Tree"

    def max_depth_for_type(self) -> int:
        if self.fractal_type == "Fractal Tree":
            return 12
        if self.fractal_type == "Sierpinski Triangle":
            return 7
        return 4

    def set_pattern_color(self, rgb: tuple[int, int, int]) -> None:
        self.pattern_color = (clamp_byte(rgb[0]), clamp_byte(rgb[1]), clamp_byte(rgb[2]))
        self.pattern_hex = rgb_to_hex(self.pattern_color)

    def set_bg_color(self, rgb: tuple[int, int, int]) -> None:
        self.bg_color = (clamp_byte(rgb[0]), clamp_byte(rgb[1]), clamp_byte(rgb[2]))
        self.bg_hex = rgb_to_hex(self.bg_color)

    def reset(self) -> None:
        self.fractal_type = "Fractal Tree"
        self.recursion_depth = 5
        self.pattern_scale = 120
        self.branch_angle = 30
        self.pixel_size = 5
        self.set_pattern_color((0, 255, 0))
        self.set_bg_color((26, 26, 26))
        self.has_generated = False
        self.line_count = 0
        self.render_ms = 0.0
        self.status_text = "Parameter & warna direset ke awal"


class RetroSlider:
    def __init__(
        self,
        rect: pygame.Rect,
        min_val: int,
        max_val: int,
        value: int,
        step: int = 1,
    ) -> None:
        self.rect = rect
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.step = step
        self.dragging = False
        self.enabled = True

    def set_range(self, min_val: int, max_val: int, value: int | None = None) -> None:
        self.min_val = min_val
        self.max_val = max_val
        if value is not None:
            self.value = value
        self.value = max(self.min_val, min(self.max_val, self.value))

    def _knob_x(self) -> int:
        if self.max_val == self.min_val:
            return self.rect.x
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        return int(self.rect.x + ratio * self.rect.width)

    def _value_from_x(self, mx: int) -> int:
        if self.max_val == self.min_val:
            return self.min_val
        ratio = max(0.0, min(1.0, (mx - self.rect.x) / self.rect.width))
        raw = self.min_val + ratio * (self.max_val - self.min_val)
        snapped = round(raw / self.step) * self.step
        return int(max(self.min_val, min(self.max_val, snapped)))

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            self.dragging = False
            return False

        hit = self.rect.inflate(10, 14)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hit.collidepoint(event.pos):
                self.dragging = True
                new_val = self._value_from_x(event.pos[0])
                changed = new_val != self.value
                self.value = new_val
                return changed
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            new_val = self._value_from_x(event.pos[0])
            changed = new_val != self.value
            self.value = new_val
            return changed
        return False

    def draw(self, surface: pygame.Surface) -> None:
        track_h = 8
        track = pygame.Rect(
            self.rect.x,
            self.rect.centery - track_h // 2,
            self.rect.width,
            track_h,
        )

        bg_col = (18, 18, 18) if self.enabled else (34, 34, 34)
        fill_col = (12, 138, 86) if self.enabled else (55, 65, 60)
        knob_col = (242, 245, 243) if self.enabled else (110, 115, 112)
        border_col = (45, 48, 46) if self.enabled else (50, 50, 50)

        pygame.draw.rect(surface, bg_col, track, border_radius=4)
        pygame.draw.rect(surface, border_col, track, width=1, border_radius=4)

        kx = self._knob_x()
        filled_w = max(0, kx - track.x)
        if filled_w > 0:
            filled = pygame.Rect(track.x, track.y, filled_w, track.height)
            pygame.draw.rect(surface, fill_col, filled, border_radius=4)

        knob_rect = pygame.Rect(kx - 5, self.rect.centery - 9, 10, 18)
        pygame.draw.rect(surface, knob_col, knob_rect, border_radius=3)
        pygame.draw.rect(surface, (20, 20, 20), knob_rect, width=1, border_radius=3)


class RetroButton:
    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        bg_color: tuple[int, int, int],
        fg_color: tuple[int, int, int],
        border_color: tuple[int, int, int],
    ) -> None:
        self.rect = rect
        self.label = label
        self.bg_color = bg_color
        self.fg_color = fg_color
        self.border_color = border_color
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        col = tuple(min(255, c + 14) for c in self.bg_color) if self.hovered else self.bg_color
        pygame.draw.rect(surface, col, self.rect, border_radius=6)
        pygame.draw.rect(surface, self.border_color, self.rect, width=1, border_radius=6)
        txt = font.render(self.label, True, self.fg_color)
        surface.blit(
            txt,
            (
                self.rect.centerx - txt.get_width() // 2,
                self.rect.centery - txt.get_height() // 2,
            ),
        )


class FractalPixUI:
    def __init__(
        self,
        width: int = 1040,
        height: int = 680,
        on_generate: Callable[[FractalUIState, pygame.Rect], int] | None = None,
        on_draw_canvas: Callable[[pygame.Surface, pygame.Rect, FractalUIState], None] | None = None,
        on_export_png: Callable[[pygame.Surface, FractalUIState], str | None] | None = None,
        on_max_pattern_scale: Callable[[FractalUIState], int] | None = None,
    ) -> None:
        pygame.init()
        pygame.display.set_caption("FractalPix - Pixel-Art Fractal")

        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()

        self.font_header = self._load_font(["consolas", "dejavusansmono", "couriernew"], 22, bold=True)
        self.font_section = self._load_font(["consolas", "dejavusansmono", "couriernew"], 17, bold=True)
        self.font_label = self._load_font(["consolas", "dejavusansmono", "couriernew"], 14, bold=True)
        self.font_mono = self._load_font(["consolas", "dejavusansmono", "couriernew"], 14, bold=True)
        self.font_small = self._load_font(["consolas", "dejavusansmono", "couriernew"], 12, bold=False)

        self.state = FractalUIState()
        self.on_generate = on_generate
        self.on_draw_canvas = on_draw_canvas
        self.on_export_png = on_export_png
        self.on_max_pattern_scale = on_max_pattern_scale

        self.col_accent = (10, 145, 88)
        self.col_panel = (43, 43, 43)
        self.col_canvas_bg = (26, 26, 26)
        self.col_text = (232, 236, 234)
        self.col_muted = (135, 142, 138)
        self.formula_popup = FormulaPopup(
            self.font_section,
            self.font_label,
            self.font_small,
            self.col_accent,
            self.col_text,
            self.col_muted,
        )

        self.dropdown_open = False
        self.dropdown_rects: list[pygame.Rect] = []

        self.active_picker_target: str | None = None
        self.picker_hue: float = 120.0
        self.picker_sat: float = 1.0
        self.picker_val: float = 1.0
        self.dragging_sv = False
        self.dragging_hue = False

        self.editing_hex_target: str | None = None
        self.hex_buffer: str = ""

        self.panel_rect = pygame.Rect(0, 0, 1, 1)
        self.canvas_outer_rect = pygame.Rect(0, 0, 1, 1)
        self.canvas_rect = pygame.Rect(0, 0, 1, 1)
        self.status_rect = pygame.Rect(0, 0, 1, 1)
        self.dropdown_box_rect = pygame.Rect(0, 0, 1, 1)

        self.pattern_hex_rect = pygame.Rect(0, 0, 1, 1)
        self.bg_hex_rect = pygame.Rect(0, 0, 1, 1)
        self.pattern_pick_btn = pygame.Rect(0, 0, 1, 1)
        self.bg_pick_btn = pygame.Rect(0, 0, 1, 1)

        self.picker_box_rect = pygame.Rect(0, 0, 1, 1)
        self.picker_sv_rect = pygame.Rect(0, 0, 1, 1)
        self.picker_hue_rect = pygame.Rect(0, 0, 1, 1)
        self.picker_random_btn = pygame.Rect(0, 0, 1, 1)
        self.picker_close_btn = pygame.Rect(0, 0, 1, 1)

        self.depth_slider = RetroSlider(pygame.Rect(0, 0, 1, 1), 0, 12, self.state.recursion_depth)
        self.scale_slider = RetroSlider(pygame.Rect(0, 0, 1, 1), 50, 150, self.state.pattern_scale)
        self.angle_slider = RetroSlider(pygame.Rect(0, 0, 1, 1), 0, 90, self.state.branch_angle)

        self.btn_generate = RetroButton(
            pygame.Rect(0, 0, 1, 1),
            "[GENERATE POLA]",
            bg_color=(24, 34, 30),
            fg_color=(16, 175, 102),
            border_color=(14, 115, 72),
        )
        self.btn_reset = RetroButton(
            pygame.Rect(0, 0, 1, 1),
            "[Reset]",
            bg_color=(29, 29, 29),
            fg_color=(220, 224, 222),
            border_color=(22, 22, 22),
        )
        self.btn_export = RetroButton(
            pygame.Rect(0, 0, 1, 1),
            "[Export PNG]",
            bg_color=(29, 29, 29),
            fg_color=(220, 224, 222),
            border_color=(22, 22, 22),
        )
        self.btn_formula = RetroButton(
            pygame.Rect(0, 0, 1, 1),
            "[Lihat Rumus]",
            bg_color=(24, 34, 30),
            fg_color=(180, 255, 215),
            border_color=(14, 115, 72),
        )

        self._layout(width, height)

    @staticmethod
    def _load_font(names: list[str], size: int, bold: bool = False) -> pygame.font.Font:
        for name in names:
            path = pygame.font.match_font(name, bold=bold)
            if path:
                return pygame.font.Font(path, size)
        return pygame.font.SysFont(None, size, bold=bold)

    def _layout(self, w: int, h: int) -> None:
        self.width = w
        self.height = h

        header_h = 46
        border_w = 3
        panel_w = max(275, min(335, int(w * 0.29)))

        self.panel_rect = pygame.Rect(
            border_w,
            header_h + border_w,
            panel_w,
            h - header_h - border_w * 2,
        )

        right_x = self.panel_rect.right + border_w
        right_w = max(260, w - right_x - border_w)
        status_h = 26

        self.canvas_outer_rect = pygame.Rect(
            right_x,
            header_h + border_w,
            right_w,
            h - header_h - border_w * 2 - status_h,
        )

        pad_c = 18
        top_c = 38
        self.canvas_rect = pygame.Rect(
            self.canvas_outer_rect.x + pad_c,
            self.canvas_outer_rect.y + top_c,
            max(120, self.canvas_outer_rect.width - pad_c * 2),
            max(120, self.canvas_outer_rect.height - top_c - pad_c),
        )

        self.status_rect = pygame.Rect(
            right_x,
            self.canvas_outer_rect.bottom,
            right_w,
            status_h,
        )

        px = max(1, self.state.pixel_size)
        self.state.grid_cols = max(1, self.canvas_rect.width // px)
        self.state.grid_rows = max(1, self.canvas_rect.height // px)

        ix = self.panel_rect.x + 18
        iw = self.panel_rect.width - 36
        y = self.panel_rect.y + 42

        y += 28
        self.dropdown_box_rect = pygame.Rect(ix, y, iw, 34)
        self.dropdown_rects = [
            pygame.Rect(ix, self.dropdown_box_rect.bottom + i * 30, iw, 30)
            for i in range(len(FRACTAL_TYPES))
        ]
        y += 58

        y += 28
        self.depth_slider.rect = pygame.Rect(ix, y + 24, iw, 20)
        y += 58

        self.scale_slider.rect = pygame.Rect(ix, y + 24, iw, 20)
        y += 58

        self.angle_slider.rect = pygame.Rect(ix, y + 24, iw, 20)
        y += 66

        y += 28
        row_h = 26
        pick_w = 24
        hex_w = 96

        self.pattern_hex_rect = pygame.Rect(self.panel_rect.right - 18 - pick_w - 6 - hex_w, y, hex_w, row_h)
        self.pattern_pick_btn = pygame.Rect(self.panel_rect.right - 18 - pick_w, y, pick_w, row_h)

        bg_y = y + 32
        self.bg_hex_rect = pygame.Rect(self.panel_rect.right - 18 - pick_w - 6 - hex_w, bg_y, hex_w, row_h)
        self.bg_pick_btn = pygame.Rect(self.panel_rect.right - 18 - pick_w, bg_y, pick_w, row_h)
        self.btn_formula.rect = pygame.Rect(ix, bg_y + row_h + 10, iw, 32)

        bot_y = self.panel_rect.bottom - 14
        sub_h = 32
        gen_h = 34
        gap = 10

        self.btn_reset.rect = pygame.Rect(ix, bot_y - sub_h, 82, sub_h)
        self.btn_export.rect = pygame.Rect(self.btn_reset.rect.right + gap, bot_y - sub_h, 114, sub_h)
        self.btn_generate.rect = pygame.Rect(ix, self.btn_reset.rect.y - gap - gen_h, iw, gen_h)

        pw, ph = 250, 210
        self.picker_box_rect = pygame.Rect(self.canvas_rect.x + 14, self.canvas_rect.y + 14, pw, ph)
        self.picker_sv_rect = pygame.Rect(self.picker_box_rect.x + 14, self.picker_box_rect.y + 38, 175, 125)
        self.picker_hue_rect = pygame.Rect(self.picker_sv_rect.right + 12, self.picker_sv_rect.y, 18, 125)
        self.picker_random_btn = pygame.Rect(self.picker_box_rect.x + 14, self.picker_sv_rect.bottom + 12, 95, 26)
        self.picker_close_btn = pygame.Rect(self.picker_box_rect.right - 84, self.picker_sv_rect.bottom + 12, 70, 26)

        self._sync_controls()
        self.formula_popup.layout(self.width, self.height, self.state)

    def _sync_controls(self) -> None:
        self.angle_slider.enabled = self.state.is_branch_angle_enabled()
        self.depth_slider.set_range(0, self.state.max_depth_for_type(), self.state.recursion_depth)
        self.state.recursion_depth = self.depth_slider.value
        max_scale = 150
        if self.on_max_pattern_scale is not None:
            max_scale = max(1, min(150, self.on_max_pattern_scale(self.state)))
        old_scale = self.state.pattern_scale
        self.scale_slider.set_range(min(50, max_scale), max_scale, old_scale)
        self.state.pattern_scale = self.scale_slider.value
        if self.state.pattern_scale != old_scale:
            self.state.status_text = (
                f"Ukuran disesuaikan ke {self.state.pattern_scale}% agar pola tidak terpotong"
            )

    def _commit_hex_input(self) -> None:
        if self.editing_hex_target is None:
            return
        parsed = parse_hex_color(self.hex_buffer)
        if parsed is not None:
            if self.editing_hex_target == "pattern":
                self.state.set_pattern_color(parsed)
                self.state.status_text = f"Warna Pola diubah ke {self.state.pattern_hex}"
            elif self.editing_hex_target == "bg":
                self.state.set_bg_color(parsed)
                self.state.status_text = f"Warna Latar diubah ke {self.state.bg_hex}"
        else:
            self.state.status_text = "Format HEX tidak valid (contoh: #00FF00 atau #FF3366)"
        self.editing_hex_target = None
        self.hex_buffer = ""

    def _open_picker(self, target: str) -> None:
        self._commit_hex_input()
        self.active_picker_target = target
        self.picker_hue = 120.0 if target == "pattern" else 0.0
        self.picker_sat = 1.0
        self.picker_val = 1.0 if target == "pattern" else 0.12
        self._apply_picker_color()

    def _apply_picker_color(self) -> None:
        rgb = hsv_to_rgb(self.picker_hue, self.picker_sat, self.picker_val)
        if self.active_picker_target == "pattern":
            self.state.set_pattern_color(rgb)
        elif self.active_picker_target == "bg":
            self.state.set_bg_color(rgb)

    def trigger_generate(self) -> None:
        self._commit_hex_input()
        px = max(1, self.state.pixel_size)
        self.state.grid_cols = max(1, self.canvas_rect.width // px)
        self.state.grid_rows = max(1, self.canvas_rect.height // px)

        t0 = time.perf_counter()
        if self.on_generate is not None:
            lines = self.on_generate(self.state, self.canvas_rect)
            self.state.line_count = int(lines)
        else:
            d = self.state.recursion_depth
            if self.state.fractal_type == "Fractal Tree":
                self.state.line_count = max(0, (2 ** d) - 1) if d > 0 else 1
            elif self.state.fractal_type == "Sierpinski Triangle":
                self.state.line_count = 3 ** (d + 1)
            else:
                self.state.line_count = 4 * (8 ** d)

        self.state.render_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        self.state.has_generated = True
        self.state.status_text = (
            f"Pola: {self.state.fractal_type} | Garis: {self.state.line_count} | "
            f"Grid: {self.state.grid_cols}x{self.state.grid_rows} | {self.state.render_ms} ms"
        )

    def trigger_reset(self) -> None:
        self.editing_hex_target = None
        self.active_picker_target = None
        self.state.reset()
        self.scale_slider.value = self.state.pattern_scale
        self.angle_slider.value = self.state.branch_angle
        self._layout(self.width, self.height)

    def trigger_export_png(self) -> None:
        self._commit_hex_input()
        if not self.state.has_generated:
            self.state.status_text = "Klik [GENERATE POLA] dulu sebelum [Export PNG]"
            return

        sub = self.screen.subsurface(self.canvas_rect).copy()
        if self.on_export_png is not None:
            saved = self.on_export_png(sub, self.state)
        else:
            out_dir = Path("exports")
            out_dir.mkdir(parents=True, exist_ok=True)
            slug = self.state.fractal_type.lower().replace(" ", "_")
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target = out_dir / f"fractalpix_{slug}_d{self.state.recursion_depth}_{stamp}.png"
            pygame.image.save(sub, str(target))
            saved = str(target)

        if saved:
            self.state.status_text = f"Tersimpan: {saved}"
        else:
            self.state.status_text = "Gagal menyimpan PNG"

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.VIDEORESIZE:
            self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            self._layout(event.w, event.h)
            return

        if self.formula_popup.handle_event(event):
            return

        if event.type == pygame.KEYDOWN and self.editing_hex_target is not None:
            if event.key == pygame.K_RETURN:
                self._commit_hex_input()
                return
            if event.key == pygame.K_ESCAPE:
                self.editing_hex_target = None
                self.hex_buffer = ""
                return
            if event.key == pygame.K_BACKSPACE:
                self.hex_buffer = self.hex_buffer[:-1]
                return
            if event.unicode and len(self.hex_buffer) < 7:
                allowed = "#0123456789abcdefABCDEF"
                if event.unicode in allowed:
                    if event.unicode == "#" and self.hex_buffer:
                        return
                    self.hex_buffer += event.unicode.upper()
            return

        if self.active_picker_target is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.picker_close_btn.collidepoint(event.pos):
                    self.active_picker_target = None
                    return
                if self.picker_random_btn.collidepoint(event.pos):
                    rand_rgb = (
                        random.randint(0, 255),
                        random.randint(0, 255),
                        random.randint(0, 255),
                    )
                    if self.active_picker_target == "pattern":
                        self.state.set_pattern_color(rand_rgb)
                    else:
                        self.state.set_bg_color(rand_rgb)
                    return
                if self.picker_sv_rect.collidepoint(event.pos):
                    self.dragging_sv = True
                    self._update_sv_from_pos(event.pos)
                    return
                if self.picker_hue_rect.collidepoint(event.pos):
                    self.dragging_hue = True
                    self._update_hue_from_pos(event.pos)
                    return
                if not self.picker_box_rect.collidepoint(event.pos):
                    self.active_picker_target = None
                    return
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_sv = False
                self.dragging_hue = False
            elif event.type == pygame.MOUSEMOTION:
                if self.dragging_sv:
                    self._update_sv_from_pos(event.pos)
                    return
                if self.dragging_hue:
                    self._update_hue_from_pos(event.pos)
                    return

        if self.dropdown_open and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, r in enumerate(self.dropdown_rects):
                if r.collidepoint(event.pos):
                    self.state.fractal_type = FRACTAL_TYPES[idx]
                    self._sync_controls()
                    self.dropdown_open = False
                    return
            self.dropdown_open = False
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.editing_hex_target is not None:
                self._commit_hex_input()

            if self.dropdown_box_rect.collidepoint(event.pos):
                self.dropdown_open = not self.dropdown_open
                return

            if self.pattern_hex_rect.collidepoint(event.pos):
                self.editing_hex_target = "pattern"
                self.hex_buffer = self.state.pattern_hex
                return
            if self.bg_hex_rect.collidepoint(event.pos):
                self.editing_hex_target = "bg"
                self.hex_buffer = self.state.bg_hex
                return

            if self.pattern_pick_btn.collidepoint(event.pos):
                self._open_picker("pattern")
                return
            if self.bg_pick_btn.collidepoint(event.pos):
                self._open_picker("bg")
                return

        if self.btn_generate.handle_event(event):
            self.trigger_generate()
            return
        if self.btn_reset.handle_event(event):
            self.trigger_reset()
            return
        if self.btn_export.handle_event(event):
            self.trigger_export_png()
            return
        if self.btn_formula.handle_event(event):
            self.formula_popup.layout(self.width, self.height, self.state)
            self.formula_popup.show()
            return

        size_bound_input_dragging = self.depth_slider.dragging or self.angle_slider.dragging
        if self.depth_slider.handle_event(event):
            self.state.recursion_depth = self.depth_slider.value
        if self.scale_slider.handle_event(event):
            self.state.pattern_scale = self.scale_slider.value
        if self.angle_slider.handle_event(event):
            self.state.branch_angle = self.angle_slider.value
        if event.type == pygame.MOUSEBUTTONUP and size_bound_input_dragging:
            self._sync_controls()

    def _update_sv_from_pos(self, pos: tuple[int, int]) -> None:
        mx, my = pos
        rx = max(0.0, min(1.0, (mx - self.picker_sv_rect.x) / self.picker_sv_rect.width))
        ry = max(0.0, min(1.0, (my - self.picker_sv_rect.y) / self.picker_sv_rect.height))
        self.picker_sat = rx
        self.picker_val = 1.0 - ry
        self._apply_picker_color()

    def _update_hue_from_pos(self, pos: tuple[int, int]) -> None:
        _, my = pos
        ry = max(0.0, min(1.0, (my - self.picker_hue_rect.y) / self.picker_hue_rect.height))
        self.picker_hue = ry * 359.0
        self._apply_picker_color()

    def _draw_header(self) -> None:
        h_rect = pygame.Rect(0, 0, self.width, 46)
        pygame.draw.rect(self.screen, self.col_panel, h_rect)
        pygame.draw.rect(self.screen, self.col_accent, h_rect, width=3)
        title = self.font_header.render("FractalPix - Pixel-Art Fractal", True, self.col_text)
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 11))

    def _draw_left_panel(self) -> None:
        pygame.draw.rect(self.screen, self.col_panel, self.panel_rect)
        pygame.draw.rect(self.screen, self.col_accent, self.panel_rect, width=3)

        p_title = self.font_section.render("Panel Control", True, self.col_text)
        self.screen.blit(p_title, (self.panel_rect.centerx - p_title.get_width() // 2, self.panel_rect.y + 12))

        ix = self.panel_rect.x + 18
        iw = self.panel_rect.width - 36

        self.screen.blit(
            self.font_section.render("Jenis Fraktal", True, self.col_text),
            (ix, self.dropdown_box_rect.y - 26),
        )
        pygame.draw.rect(self.screen, (32, 32, 32), self.dropdown_box_rect, border_radius=8)
        pygame.draw.rect(self.screen, (18, 18, 18), self.dropdown_box_rect, width=2, border_radius=8)

        val_txt = self.font_mono.render(self.state.fractal_type, True, self.col_text)
        self.screen.blit(
            val_txt,
            (self.dropdown_box_rect.x + 12, self.dropdown_box_rect.centery - val_txt.get_height() // 2),
        )
        tri = self.font_small.render("▼", True, self.col_text)
        self.screen.blit(
            tri,
            (self.dropdown_box_rect.right - 22, self.dropdown_box_rect.centery - tri.get_height() // 2),
        )

        self.screen.blit(
            self.font_section.render("Parameter Pola", True, self.col_text),
            (ix, self.depth_slider.rect.y - 50),
        )

        self._draw_param_row(
            "Kedalaman Rekursi :",
            f"[{self.state.recursion_depth}]",
            self.depth_slider.rect.y - 22,
            True,
        )
        self.depth_slider.draw(self.screen)

        self._draw_param_row(
            "Ukuran Pola :",
            f"[{self.state.pattern_scale}]",
            self.scale_slider.rect.y - 22,
            True,
        )
        self.scale_slider.draw(self.screen)

        ang_en = self.state.is_branch_angle_enabled()
        ang_str = f"[{self.state.branch_angle}°]" if ang_en else "[-]"
        self._draw_param_row("Sudut Cabang :", ang_str, self.angle_slider.rect.y - 22, ang_en)
        self.angle_slider.draw(self.screen)

        sec_col_y = self.pattern_hex_rect.y - 26
        self.screen.blit(self.font_section.render("Pengaturan warna", True, self.col_text), (ix, sec_col_y))

        self.screen.blit(
            self.font_label.render("Warna Pola :", True, self.col_text),
            (ix, self.pattern_hex_rect.centery - 8),
        )
        self._draw_hex_box(
            self.pattern_hex_rect,
            self.state.pattern_color,
            self.state.pattern_hex,
            is_editing=(self.editing_hex_target == "pattern"),
        )
        self._draw_swatch_btn(self.pattern_pick_btn, self.state.pattern_color)

        self.screen.blit(
            self.font_label.render("Warna Latar :", True, self.col_text),
            (ix, self.bg_hex_rect.centery - 8),
        )
        self._draw_hex_box(
            self.bg_hex_rect,
            self.state.bg_color,
            self.state.bg_hex,
            is_editing=(self.editing_hex_target == "bg"),
        )
        self._draw_swatch_btn(self.bg_pick_btn, self.state.bg_color)
        self.btn_formula.draw(self.screen, self.font_mono)

        self.screen.blit(
            self.font_section.render("Aksi", True, self.col_text),
            (ix, self.btn_generate.rect.y - 26),
        )
        self.btn_generate.draw(self.screen, self.font_mono)
        self.btn_reset.draw(self.screen, self.font_mono)
        self.btn_export.draw(self.screen, self.font_mono)

        if self.dropdown_open:
            menu_r = pygame.Rect(
                self.dropdown_rects[0].x,
                self.dropdown_rects[0].y,
                iw,
                len(FRACTAL_TYPES) * 30,
            )
            pygame.draw.rect(self.screen, (30, 30, 30), menu_r, border_radius=6)
            pygame.draw.rect(self.screen, self.col_accent, menu_r, width=1, border_radius=6)
            for idx, r in enumerate(self.dropdown_rects):
                if r.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(self.screen, (48, 52, 50), r, border_radius=4)
                item_s = self.font_mono.render(FRACTAL_TYPES[idx], True, self.col_text)
                self.screen.blit(item_s, (r.x + 12, r.centery - item_s.get_height() // 2))

    def _draw_param_row(self, label: str, val_str: str, y: int, enabled: bool) -> None:
        ix = self.panel_rect.x + 18
        iw = self.panel_rect.width - 36
        c_lbl = self.col_text if enabled else self.col_muted
        c_val = self.col_text if enabled else self.col_muted

        s_lbl = self.font_label.render(label, True, c_lbl)
        s_val = self.font_mono.render(val_str, True, c_val)
        self.screen.blit(s_lbl, (ix, y))
        self.screen.blit(s_val, (ix + iw - s_val.get_width(), y))

    def _draw_hex_box(
        self,
        rect: pygame.Rect,
        rgb: tuple[int, int, int],
        hex_val: str,
        is_editing: bool,
    ) -> None:
        display_str = f"[{self.hex_buffer}_]" if is_editing else f"[{hex_val}]"
        pygame.draw.rect(self.screen, (22, 22, 22), rect, border_radius=4)
        border_c = (0, 255, 0) if is_editing else (90, 95, 92)
        pygame.draw.rect(self.screen, border_c, rect, width=1, border_radius=4)

        lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
        text_col = rgb if lum >= 55 else (225, 228, 226)
        txt = self.font_mono.render(display_str, True, text_col)
        self.screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    def _draw_swatch_btn(self, rect: pygame.Rect, rgb: tuple[int, int, int]) -> None:
        pygame.draw.rect(self.screen, rgb, rect, border_radius=4)
        pygame.draw.rect(self.screen, (210, 215, 212), rect, width=1, border_radius=4)

    def _draw_right_canvas_and_status(self) -> None:
        pygame.draw.rect(self.screen, self.col_panel, self.canvas_outer_rect)
        pygame.draw.rect(self.screen, self.col_accent, self.canvas_outer_rect, width=3)

        c_title = self.font_section.render("Kanvas", True, self.col_text)
        self.screen.blit(
            c_title,
            (self.canvas_outer_rect.centerx - c_title.get_width() // 2, self.canvas_outer_rect.y + 10),
        )

        bg = self.state.bg_color if self.state.has_generated else self.col_canvas_bg
        pygame.draw.rect(self.screen, bg, self.canvas_rect)
        pygame.draw.rect(self.screen, (15, 15, 15), self.canvas_rect, width=2)

        if self.state.has_generated and self.on_draw_canvas is not None:
            self.on_draw_canvas(self.screen, self.canvas_rect, self.state)

        pygame.draw.rect(self.screen, (34, 34, 34), self.status_rect)
        pygame.draw.rect(self.screen, self.col_accent, self.status_rect, width=2)
        st = self.font_small.render(self.state.status_text, True, self.col_text)
        self.screen.blit(st, (self.status_rect.x + 10, self.status_rect.centery - st.get_height() // 2))

    def _draw_color_picker_popup(self) -> None:
        if self.active_picker_target is None:
            return

        pygame.draw.rect(self.screen, (32, 34, 33), self.picker_box_rect, border_radius=8)
        pygame.draw.rect(self.screen, self.col_accent, self.picker_box_rect, width=2, border_radius=8)

        target_lbl = "Warna Pola" if self.active_picker_target == "pattern" else "Warna Latar"
        title = self.font_small.render(f"Pilih {target_lbl} (bebas)", True, self.col_text)
        self.screen.blit(title, (self.picker_box_rect.x + 14, self.picker_box_rect.y + 12))

        sv_surf = pygame.Surface((self.picker_sv_rect.width, self.picker_sv_rect.height))
        base_hue = hsv_to_rgb(self.picker_hue, 1.0, 1.0)
        for x in range(sv_surf.get_width()):
            s = x / max(1, sv_surf.get_width() - 1)
            top_c = (
                int(255 * (1 - s) + base_hue[0] * s),
                int(255 * (1 - s) + base_hue[1] * s),
                int(255 * (1 - s) + base_hue[2] * s),
            )
            pygame.draw.line(sv_surf, top_c, (x, 0), (x, sv_surf.get_height() - 1))
        dark_overlay = pygame.Surface((sv_surf.get_width(), sv_surf.get_height()), pygame.SRCALPHA)
        for y in range(dark_overlay.get_height()):
            alpha = int(255 * (y / max(1, dark_overlay.get_height() - 1)))
            pygame.draw.line(dark_overlay, (0, 0, 0, alpha), (0, y), (dark_overlay.get_width() - 1, y))
        sv_surf.blit(dark_overlay, (0, 0))
        self.screen.blit(sv_surf, self.picker_sv_rect.topleft)
        pygame.draw.rect(self.screen, (180, 185, 182), self.picker_sv_rect, width=1)

        for y in range(self.picker_hue_rect.height):
            h = (y / max(1, self.picker_hue_rect.height - 1)) * 359.0
            pygame.draw.line(
                self.screen,
                hsv_to_rgb(h, 1.0, 1.0),
                (self.picker_hue_rect.x, self.picker_hue_rect.y + y),
                (self.picker_hue_rect.right - 1, self.picker_hue_rect.y + y),
            )
        pygame.draw.rect(self.screen, (180, 185, 182), self.picker_hue_rect, width=1)

        pygame.draw.rect(self.screen, (48, 52, 50), self.picker_random_btn, border_radius=5)
        pygame.draw.rect(self.screen, (120, 125, 122), self.picker_random_btn, width=1, border_radius=5)
        r_txt = self.font_small.render("[Random]", True, self.col_text)
        self.screen.blit(
            r_txt,
            (
                self.picker_random_btn.centerx - r_txt.get_width() // 2,
                self.picker_random_btn.centery - r_txt.get_height() // 2,
            ),
        )

        pygame.draw.rect(self.screen, (18, 65, 45), self.picker_close_btn, border_radius=5)
        pygame.draw.rect(self.screen, self.col_accent, self.picker_close_btn, width=1, border_radius=5)
        c_txt = self.font_small.render("[Selesai]", True, (180, 255, 215))
        self.screen.blit(
            c_txt,
            (
                self.picker_close_btn.centerx - c_txt.get_width() // 2,
                self.picker_close_btn.centery - c_txt.get_height() // 2,
            ),
        )

    def render(self) -> None:
        self.screen.fill((20, 20, 20))
        self._draw_header()
        self._draw_left_panel()
        self._draw_right_canvas_and_status()
        self._draw_color_picker_popup()
        self.formula_popup.draw(self.screen, self.state)
        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_event(event)
            self.render()
            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    FractalPixUI().run()