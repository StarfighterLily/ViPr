"""Lightweight UI elements for node bodies (Pygame).

Exports:
- NodeSlider: horizontal slider for adjusting numeric values on nodes

The slider is designed to be embedded inside node rendering code without
introducing additional frameworks. It handles drawing and mouse interaction.
"""


import pygame
from typing import Optional, Tuple, Callable
from functools import lru_cache


class NodeSlider:
    # LRU cache for rendered text surfaces (font id, text, color)
    @staticmethod
    @lru_cache(maxsize=128)
    def _get_text_surface(font_id, text, color):
        # font_id: id(font) to distinguish different font objects
        # color: tuple (r,g,b)
        # This is a staticmethod so it can be cached per font/text/color
        # font_id must be passed in, not the font object itself
        font = pygame.font.Font(None, 14) if font_id is None else NodeSlider._font_from_id(font_id)
        return font.render(text, True, color)

    @staticmethod
    def _font_from_id(font_id):
        # This is a fallback; in practice, font_id should be id(self.font)
        # If font_id is None, return default font
        return pygame.font.Font(None, 14)

    def __init__(
        self,
        x: int,
        y: int,
        width: int = 120,
        min_value: float = 0.0,
        max_value: float = 1.0,
        value: float = 0.0,
        step: Optional[float] = None,
        label: Optional[str] = None,
        on_change: Optional[Callable[[float], None]] = None,
        colors: Optional[Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]]] = None,
        font: Optional[pygame.font.Font] = None,
        enabled: bool = True,
    ):
        self.x = x
        self.y = y
        self.width = max(40, int(width))
        self.height = 18  # compact height for node body
        self.min = float(min_value)
        self.max = float(max_value)
        self.value = float(value)
        self.step = step
        self.label = label
        self.on_change = on_change
        self.enabled = enabled

        # Colors: (track, fill, knob)
        if colors is None:
            self.track_color = (80, 80, 80)
            self.fill_color = (70, 130, 180)  # steel blue
            self.knob_color = (230, 230, 230)
        else:
            self.track_color, self.fill_color, self.knob_color = colors

        # Text color derived from knob contrast
        self.text_color = (240, 240, 240)

        self.font = font or pygame.font.SysFont("consolas", 14)

        # Internal interaction state
        self._dragging = False
        self._drag_offset_x = 0
        self._knob_radius = 7
        self._padding = 6
        self._rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self._track_rect = pygame.Rect(0, 0, 0, 0)
        self.update_layout()

        # Clamp initial value
        self._set_value_internal(self.value, notify=False)

    # Public API
    def draw(self, surface: pygame.Surface):
        # Track
        track_y = self.y + self.height // 2
        pygame.draw.rect(surface, self.track_color, self._track_rect, border_radius=3)

        # Fill based on value
        t = 0.0 if self.max == self.min else (self.value - self.min) / (self.max - self.min)
        t = max(0.0, min(1.0, t))
        fill_w = int(t * self._track_rect.width)
        fill_rect = pygame.Rect(self._track_rect.left, self._track_rect.top, fill_w, self._track_rect.height)
        pygame.draw.rect(surface, self.fill_color if self.enabled else (120, 120, 120), fill_rect, border_radius=3)

        # Knob
        knob_x = self._track_rect.left + fill_w
        knob_pos = (knob_x, track_y)
        pygame.draw.circle(surface, self.knob_color if self.enabled else (180, 180, 180), knob_pos, self._knob_radius)
        pygame.draw.circle(surface, (50, 50, 50), knob_pos, self._knob_radius, 1)

        # Label and value (with text surface cache)
        font_id = id(self.font)
        if self.label:
            label_surf = self._get_text_surface(font_id, self.label, self.text_color)
            surface.blit(label_surf, (self.x, self.y - label_surf.get_height()))

        val_text = self._format_value(self.value)
        value_surf = self._get_text_surface(font_id, val_text, self.text_color)
        surface.blit(value_surf, (self._rect.right - value_surf.get_width(), self._rect.bottom))

    def handle_event(self, event: pygame.event.Event):
        if not self.enabled:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._hit_knob(event.pos) or self._track_rect.collidepoint(event.pos):
                self._dragging = True
                self._update_from_mouse(event.pos)
        elif event.type == pygame.MOUSEMOTION:
            if self._dragging:
                self._update_from_mouse(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._dragging:
                self._dragging = False

    def set_bounds(self, min_value: float, max_value: float):
        self.min = float(min_value)
        self.max = float(max_value)
        self._set_value_internal(self.value, notify=False)

    def set_value(self, value: float):
        self._set_value_internal(value, notify=True)

    def get_value(self) -> float:
        return self.value

    def set_step(self, step: Optional[float]):
        self.step = step
        self._set_value_internal(self.value, notify=False)

    def set_enabled(self, enabled: bool):
        self.enabled = enabled

    def set_position(self, x: int, y: int):
        self.x = x
        self.y = y
        self._rect.topleft = (x, y)
        self.update_layout()

    def from_rect(self, rect: pygame.Rect):
        self.x, self.y, self.width, self.height = rect.x, rect.y, rect.width, rect.height
        self._rect = rect.copy()
        self.update_layout()

    def hit_test(self, pos: Tuple[int, int]) -> bool:
        return self._rect.collidepoint(pos)

    def update_layout(self):
        track_h = 6
        track_x = self.x + self._padding
        track_y = self.y + (self.height // 2) - (track_h // 2)
        track_w = self.width - (self._padding * 2)
        self._track_rect = pygame.Rect(track_x, track_y, max(1, track_w), track_h)

    # Internal helpers
    def _hit_knob(self, pos: Tuple[int, int]) -> bool:
        t = 0.0 if self.max == self.min else (self.value - self.min) / (self.max - self.min)
        t = max(0.0, min(1.0, t))
        knob_x = self._track_rect.left + int(t * self._track_rect.width)
        knob_y = self.y + self.height // 2
        knob_rect = pygame.Rect(0, 0, self._knob_radius * 2 + 4, self._knob_radius * 2 + 4)
        knob_rect.center = (knob_x, knob_y)
        return knob_rect.collidepoint(pos)

    def _update_from_mouse(self, pos: Tuple[int, int]):
        x = pos[0]
        x = max(self._track_rect.left, min(self._track_rect.right, x))
        t = (x - self._track_rect.left) / max(1, self._track_rect.width)
        new_value = self.min + t * (self.max - self.min)
        if self.step and self.step > 0:
            steps = round((new_value - self.min) / self.step)
            new_value = self.min + steps * self.step
        self._set_value_internal(new_value, notify=True)

    def _set_value_internal(self, value: float, notify: bool):
        clamped = max(self.min, min(self.max, float(value)))
        if self.step and self.step > 0:
            steps = round((clamped - self.min) / self.step)
            clamped = self.min + steps * self.step
            clamped = max(self.min, min(self.max, clamped))
        changed = (clamped != self.value)
        self.value = clamped
        if notify and changed and self.on_change:
            try:
                self.on_change(self.value)
            except Exception:
                # Avoid breaking UI due to callback errors
                pass

    def _format_value(self, v: float) -> str:
        if self.step and self.step >= 1:
            return str(int(round(v)))
        # Trim trailing zeros for neat display
        txt = f"{v:.3f}"
        return txt.rstrip("0").rstrip(".")
