from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from ui import FractalUIState


class FormulaPopup:
    def __init__(
        self,
        font_section: pygame.font.Font,
        font_label: pygame.font.Font,
        font_small: pygame.font.Font,
        accent_color: tuple[int, int, int],
        text_color: tuple[int, int, int],
        muted_color: tuple[int, int, int],
    ) -> None:
        self.font_section = font_section
        self.font_label = font_label
        self.font_small = font_small
        self.accent_color = accent_color
        self.text_color = text_color
        self.muted_color = muted_color
        self.visible = False
        self.rect = pygame.Rect(0, 0, 1, 1)
        self.close_rect = pygame.Rect(0, 0, 1, 1)

    @staticmethod
    def _formula_lines(state: FractalUIState) -> list[str]:
        depth = state.recursion_depth

        if state.fractal_type == "Fractal Tree":
            count = 0 if depth <= 0 else 2 ** depth - 1
            return [
                "Jumlah garis: L(n)=2^n-1 untuk n>=1; n=0 menghasilkan 0.",
                "Setiap ruas sebelum level akhir bercabang menjadi 2.",
                "Panjang cabang level k: l_k=l_0*0.7^k.",
                "Sudut cabang kiri/kanan: theta=+/- sudut cabang.",
                f"Sekarang d={depth}: {count} garis.",
            ]
        if state.fractal_type == "Sierpinski Triangle":
            count = 3 ** (depth + 1)
            return [
                "Titik tengah: M(P,Q)=((xP+xQ)/2, (yP+yQ)/2).",
                "Tiap segitiga membentuk 3 sub-segitiga di sudut.",
                "Jumlah garis: T(0)=3; T(n)=3*T(n-1)=3^(n+1).",
                f"Sekarang d={depth}: {count} garis.",
            ]

        count = 4 * 8 ** depth
        return [
            "Setiap persegi dibagi menjadi grid 3x3; sel tengah dihapus.",
            "Delapan sub-persegi diteruskan ke tahap berikutnya.",
            "Persegi level n: S(n)=8*S(n-1)=8^n.",
            "Jumlah garis: C(n)=4*S(n)=4*8^n.",
            "Panjang sisi level n: s_n=s_0/3^n.",
            f"Sekarang d={depth}: {count} garis.",
        ]

    def _wrapped_lines(self, state: FractalUIState, max_width: int) -> list[str]:
        wrapped: list[str] = []
        for text in self._formula_lines(state):
            line = ""
            for word in text.split():
                candidate = f"{line} {word}".strip()
                if line and self.font_label.size(candidate)[0] > max_width:
                    wrapped.append(line)
                    line = word
                else:
                    line = candidate
            if line:
                wrapped.append(line)
        return wrapped

    def layout(self, width: int, height: int, state: FractalUIState) -> None:
        popup_width = min(760, max(320, width - 48))
        lines = self._wrapped_lines(state, popup_width - 44)
        popup_height = min(height - 32, max(300, 112 + len(lines) * 28 + 48))
        self.rect = pygame.Rect(
            (width - popup_width) // 2,
            (height - popup_height) // 2,
            popup_width,
            popup_height,
        )
        self.close_rect = pygame.Rect(
            self.rect.right - 48,
            self.rect.y + 12,
            34,
            28,
        )

    def show(self) -> None:
        self.visible = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible:
            return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.visible = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.close_rect.collidepoint(event.pos):
                self.visible = False
        return True

    def draw(self, surface: pygame.Surface, state: FractalUIState) -> None:
        if not self.visible:
            return

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (32, 36, 34), self.rect, border_radius=8)
        pygame.draw.rect(surface, self.accent_color, self.rect, width=3, border_radius=8)

        title = self.font_section.render(f"Rumus - {state.fractal_type}", True, self.text_color)
        surface.blit(title, (self.rect.x + 22, self.rect.y + 16))

        pygame.draw.rect(surface, (45, 48, 46), self.close_rect, border_radius=5)
        pygame.draw.rect(surface, self.accent_color, self.close_rect, width=1, border_radius=5)
        close_text = self.font_small.render("[X]", True, self.text_color)
        surface.blit(
            close_text,
            (
                self.close_rect.centerx - close_text.get_width() // 2,
                self.close_rect.centery - close_text.get_height() // 2,
            ),
        )

        for index, line in enumerate(self._wrapped_lines(state, self.rect.width - 44)):
            text = self.font_label.render(line, True, self.text_color)
            surface.blit(text, (self.rect.x + 22, self.rect.y + 66 + index * 28))

        footer = self.font_small.render(
            "Koordinat garis dibulatkan, lalu dirasterisasi menjadi piksel oleh Bresenham.",
            True,
            self.muted_color,
        )
        surface.blit(
            footer,
            (self.rect.x + 22, self.rect.bottom - footer.get_height() - 16),
        )
