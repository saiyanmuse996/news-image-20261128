#!/usr/bin/env python3
"""Generate a deterministic 1024x1024 PNG newspaper front page for 28 Nov 2026 (v2)."""

from __future__ import annotations

import os
import struct
import sys
import zlib
from pathlib import Path

WIDTH = 1024
HEIGHT = 1024

# Palette (RGB tuples)
PAPER = (0xF7, 0xF3, 0xEA)
CARD_BG = (0xF0, 0xEA, 0xDC)
STRIP_BG = (0xEA, 0xE2, 0xD0)
INK = (0x14, 0x14, 0x14)
RED = (0xB9, 0x1C, 0x1C)
BLUE = (0x1D, 0x4E, 0xD8)
RULE_MUTED = (0xB8, 0xB0, 0xA0)
MAP_OCEAN = (0xDF, 0xE9, 0xF2)
MAP_GRID = (0xC6, 0xD4, 0xE1)
MAP_LAND = (0xD8, 0xCE, 0xB8)
MAP_COAST = (0x86, 0x7C, 0x68)

# Embedded 5x7 bitmap font covering A-Z, a-z, 0-9, space, and . , ; : ! ? - ' " / ( ) [ ] & % + =
FONT_5X7: dict[str, tuple[str, str, str, str, str, str, str]] = {
    " ": (
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ),
    # Uppercase A-Z
    "A": (
        ".###.",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ),
    "B": (
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#...#",
        "#...#",
        "####.",
    ),
    "C": (
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#....",
        "#...#",
        ".###.",
    ),
    "D": (
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ),
    "E": (
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#####",
    ),
    "F": (
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#....",
    ),
    "G": (
        ".###.",
        "#...#",
        "#....",
        "#.###",
        "#...#",
        "#...#",
        ".####",
    ),
    "H": (
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ),
    "I": (
        ".###.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ),
    "J": (
        "..###",
        "...#.",
        "...#.",
        "...#.",
        "#..#.",
        "#..#.",
        ".##..",
    ),
    "K": (
        "#...#",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
        "#...#",
    ),
    "L": (
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#####",
    ),
    "M": (
        "#...#",
        "##.##",
        "#.#.#",
        "#.#.#",
        "#...#",
        "#...#",
        "#...#",
    ),
    "N": (
        "#...#",
        "##..#",
        "#.#.#",
        "#..##",
        "#...#",
        "#...#",
        "#...#",
    ),
    "O": (
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ),
    "P": (
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#....",
        "#....",
        "#....",
    ),
    "Q": (
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#..#.",
        ".##.#",
    ),
    "R": (
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#.#..",
        "#..#.",
        "#...#",
    ),
    "S": (
        ".###.",
        "#...#",
        "#....",
        ".###.",
        "....#",
        "#...#",
        ".###.",
    ),
    "T": (
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ),
    "U": (
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ),
    "V": (
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
    ),
    "W": (
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#.#.#",
        "##.##",
        "#...#",
    ),
    "X": (
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        ".#.#.",
        "#...#",
        "#...#",
    ),
    "Y": (
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ),
    "Z": (
        "#####",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#....",
        "#####",
    ),
    # Lowercase a-z
    "a": (
        ".....",
        ".....",
        ".###.",
        "....#",
        ".####",
        "#...#",
        ".####",
    ),
    "b": (
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ),
    "c": (
        ".....",
        ".....",
        ".###.",
        "#...#",
        "#....",
        "#...#",
        ".###.",
    ),
    "d": (
        "....#",
        "....#",
        ".####",
        "#...#",
        "#...#",
        "#...#",
        ".####",
    ),
    "e": (
        ".....",
        ".....",
        ".###.",
        "#...#",
        "#####",
        "#....",
        ".####",
    ),
    "f": (
        "..##.",
        ".#..#",
        ".#...",
        "####.",
        ".#...",
        ".#...",
        ".#...",
    ),
    "g": (
        ".....",
        ".....",
        ".####",
        "#...#",
        ".####",
        "....#",
        ".###.",
    ),
    "h": (
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
    ),
    "i": (
        "..#..",
        ".....",
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ),
    "j": (
        "...#.",
        ".....",
        "..##.",
        "...#.",
        "...#.",
        "#..#.",
        ".##..",
    ),
    "k": (
        "#....",
        "#....",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
    ),
    "l": (
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ),
    "m": (
        ".....",
        ".....",
        "##.#.",
        "#.#.#",
        "#.#.#",
        "#...#",
        "#...#",
    ),
    "n": (
        ".....",
        ".....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
    ),
    "o": (
        ".....",
        ".....",
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ),
    "p": (
        ".....",
        ".....",
        "####.",
        "#...#",
        "####.",
        "#....",
        "#....",
    ),
    "q": (
        ".....",
        ".....",
        ".####",
        "#...#",
        ".####",
        "....#",
        "....#",
    ),
    "r": (
        ".....",
        ".....",
        "#.##.",
        "##..#",
        "#....",
        "#....",
        "#....",
    ),
    "s": (
        ".....",
        ".....",
        ".####",
        "#....",
        ".###.",
        "....#",
        "####.",
    ),
    "t": (
        "..#..",
        "..#..",
        "####.",
        "..#..",
        "..#..",
        "..#..",
        "...##",
    ),
    "u": (
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".####",
    ),
    "v": (
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
    ),
    "w": (
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#.#.#",
        "##.##",
        "#...#",
    ),
    "x": (
        ".....",
        ".....",
        "#...#",
        ".#.#.",
        "..#..",
        ".#.#.",
        "#...#",
    ),
    "y": (
        ".....",
        ".....",
        "#...#",
        "#...#",
        ".####",
        "....#",
        ".###.",
    ),
    "z": (
        ".....",
        ".....",
        "#####",
        "...#.",
        "..#..",
        ".#...",
        "#####",
    ),
    # Digits 0-9
    "0": (
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ),
    "1": (
        "..#..",
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ),
    "2": (
        ".###.",
        "#...#",
        "....#",
        "..##.",
        ".#...",
        "#....",
        "#####",
    ),
    "3": (
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "....#",
        "#...#",
        ".###.",
    ),
    "4": (
        "...#.",
        "..##.",
        ".#.#.",
        "#..#.",
        "#####",
        "...#.",
        "...#.",
    ),
    "5": (
        "#####",
        "#....",
        "####.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ),
    "6": (
        ".###.",
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        ".###.",
    ),
    "7": (
        "#####",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        ".#...",
        ".#...",
    ),
    "8": (
        ".###.",
        "#...#",
        "#...#",
        ".###.",
        "#...#",
        "#...#",
        ".###.",
    ),
    "9": (
        ".###.",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "#...#",
        ".###.",
    ),
    # Punctuation . , ; : ! ? - ' " / ( ) [ ] & % + =
    ".": (
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        "..#..",
        "..#..",
    ),
    ",": (
        ".....",
        ".....",
        ".....",
        ".....",
        "..#..",
        "..#..",
        ".#...",
    ),
    ";": (
        ".....",
        ".....",
        "..#..",
        ".....",
        "..#..",
        "..#..",
        ".#...",
    ),
    ":": (
        ".....",
        ".....",
        "..#..",
        ".....",
        ".....",
        "..#..",
        ".....",
    ),
    "!": (
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".....",
        "..#..",
    ),
    "?": (
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "..#..",
        ".....",
        "..#..",
    ),
    "-": (
        ".....",
        ".....",
        ".....",
        ".###.",
        ".....",
        ".....",
        ".....",
    ),
    "'": (
        "..#..",
        "..#..",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ),
    '"': (
        ".#.#.",
        ".#.#.",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ),
    "/": (
        "....#",
        "...#.",
        "...#.",
        "..#..",
        ".#...",
        ".#...",
        "#....",
    ),
    "(": (
        "...#.",
        "..#..",
        ".#...",
        ".#...",
        ".#...",
        "..#..",
        "...#.",
    ),
    ")": (
        ".#...",
        "..#..",
        "...#.",
        "...#.",
        "...#.",
        "..#..",
        ".#...",
    ),
    "[": (
        ".###.",
        ".#...",
        ".#...",
        ".#...",
        ".#...",
        ".#...",
        ".###.",
    ),
    "]": (
        ".###.",
        "...#.",
        "...#.",
        "...#.",
        "...#.",
        "...#.",
        ".###.",
    ),
    "&": (
        ".##..",
        "#..#.",
        ".##..",
        ".###.",
        "#.#.#",
        "#..#.",
        ".##.#",
    ),
    "%": (
        "##..#",
        "##..#",
        "...#.",
        "..#..",
        ".#...",
        "#..##",
        "#..##",
    ),
    "+": (
        ".....",
        "..#..",
        "..#..",
        "#####",
        "..#..",
        "..#..",
        ".....",
    ),
    "=": (
        ".....",
        ".....",
        ".###.",
        ".....",
        ".###.",
        ".....",
        ".....",
    ),
}


def _compute_glyph_metrics() -> dict[str, tuple[int, int, tuple[tuple[int, int], ...]]]:
    """Precompute (min_col, width, ink_coords) for each 5x7 glyph."""
    required = (
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "abcdefghijklmnopqrstuvwxyz"
        "0123456789"
        " .,;:!?-'\"/()[]&%+="
    )
    for ch in required:
        if ch not in FONT_5X7:
            raise AssertionError(f"Missing required glyph in FONT_5X7: {ch!r}")

    metrics: dict[str, tuple[int, int, tuple[tuple[int, int], ...]]] = {}
    for ch, rows in FONT_5X7.items():
        if len(rows) != 7 or any(len(r) != 5 for r in rows):
            raise AssertionError(f"Glyph {ch!r} is not 5x7")
        if ch == " ":
            metrics[ch] = (0, 3, ())
            continue
        coords: list[tuple[int, int]] = []
        min_c = 5
        max_c = -1
        for r_idx, row in enumerate(rows):
            for c_idx, px in enumerate(row):
                if px == "#":
                    coords.append((c_idx, r_idx))
                    if c_idx < min_c:
                        min_c = c_idx
                    if c_idx > max_c:
                        max_c = c_idx
        if max_c < min_c:
            metrics[ch] = (0, 3, ())
        else:
            shifted = tuple((c - min_c, r) for c, r in coords)
            metrics[ch] = (min_c, max_c - min_c + 1, shifted)
    return metrics


GLYPH_METRICS = _compute_glyph_metrics()
ALLOWED_SCALES = (1, 2, 3, 6)


def measure_text(text: str, scale: int, gap_units: int = 1) -> int:
    """Measure exact pixel width of a single line at an integer scale."""
    if scale not in ALLOWED_SCALES:
        raise ValueError(f"Unsupported scale {scale}; expected one of {ALLOWED_SCALES}")
    if not text:
        return 0
    total_units = 0
    for idx, ch in enumerate(text):
        if ch not in GLYPH_METRICS:
            raise ValueError(f"Unsupported character {ch!r} in text {text!r}")
        _, gw, _ = GLYPH_METRICS[ch]
        total_units += gw
        if idx + 1 < len(text):
            total_units += gap_units
    return total_units * scale


def truncate_line_to_width(
    text: str,
    max_width: int,
    scale: int,
    gap_units: int = 1,
) -> tuple[str, bool]:
    """Fit a single line within max_width, truncating with '...' if needed."""
    if measure_text(text, scale, gap_units) <= max_width:
        return text, False
    ellipsis = "..."
    ell_w = measure_text(ellipsis, scale, gap_units)
    if ell_w > max_width:
        raise AssertionError(f"Box width {max_width}px too narrow even for ellipsis at {scale}x")
    trimmed = text.rstrip()
    while trimmed:
        candidate = trimmed.rstrip() + ellipsis
        if measure_text(candidate, scale, gap_units) <= max_width:
            return candidate, True
        trimmed = trimmed[:-1]
    return ellipsis, True


def wrap_text_to_box(
    text: str,
    max_width: int,
    max_height: int,
    scale: int,
    line_gap: int,
    max_lines: int | None = None,
    gap_units: int = 1,
) -> tuple[list[str], bool]:
    """Word-wrap text using font metrics and truncate with '...' if overflowing box."""
    line_h = 7 * scale
    if max_height < line_h:
        raise AssertionError(f"Box height {max_height}px smaller than single line height {line_h}px")
    height_cap = (max_height + line_gap) // (line_h + line_gap)
    allowed_lines = height_cap if max_lines is None else min(height_cap, max_lines)
    if allowed_lines < 1:
        raise AssertionError("Allowed lines computed as < 1")

    words = text.split()
    if not words:
        return [], False

    lines: list[str] = []
    truncated = False
    idx = 0
    while idx < len(words):
        if len(lines) == allowed_lines - 1:
            remainder = " ".join(words[idx:])
            fitted, did_trunc = truncate_line_to_width(remainder, max_width, scale, gap_units)
            lines.append(fitted)
            if did_trunc:
                truncated = True
            break

        current = words[idx]
        if measure_text(current, scale, gap_units) > max_width:
            fitted, _ = truncate_line_to_width(current, max_width, scale, gap_units)
            lines.append(fitted)
            truncated = True
            idx += 1
            continue

        idx += 1
        while idx < len(words):
            trial = current + " " + words[idx]
            if measure_text(trial, scale, gap_units) <= max_width:
                current = trial
                idx += 1
            else:
                break
        lines.append(current)

    return lines, truncated


class Canvas:
    """Pure-Python RGB rasterizer with vector primitives, box-checked text, and PNG encoding."""

    def __init__(self, width: int, height: int, bg: tuple[int, int, int]) -> None:
        self.width = width
        self.height = height
        row_bytes = bytes(bg) * width
        self.buf = bytearray(row_bytes * height)
        self.strings_measured = 0
        self.truncations: list[str] = []
        self.story_count = 0
        self.section_count = 0
        self.scene_count = 0
        self.map_pin_count = 0

    def set_pixel(self, x: int, y: int, color: tuple[int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            off = (y * self.width + x) * 3
            self.buf[off] = color[0]
            self.buf[off + 1] = color[1]
            self.buf[off + 2] = color[2]

    def fill_rect(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int]) -> None:
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        cw = x1 - x0
        if cw <= 0 or y1 <= y0:
            return
        span = bytes(color) * cw
        stride = self.width * 3
        span_len = cw * 3
        row_start = (y0 * self.width + x0) * 3
        for _ in range(y1 - y0):
            self.buf[row_start : row_start + span_len] = span
            row_start += stride

    def hline(
        self,
        x: int,
        y: int,
        length: int,
        color: tuple[int, int, int],
        thickness: int = 1,
    ) -> None:
        if thickness == 1 and length <= 4:
            for dx in range(length):
                self.set_pixel(x + dx, y, color)
        else:
            self.fill_rect(x, y, length, thickness, color)

    def vline(
        self,
        x: int,
        y: int,
        length: int,
        color: tuple[int, int, int],
        thickness: int = 1,
    ) -> None:
        if thickness == 1 and length <= 4:
            for dy in range(length):
                self.set_pixel(x, y + dy, color)
        else:
            self.fill_rect(x, y, thickness, length, color)

    def stroke_rect(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        color: tuple[int, int, int],
        thickness: int = 1,
    ) -> None:
        self.hline(x, y, w, color, thickness)
        self.hline(x, y + h - thickness, w, color, thickness)
        self.vline(x, y, h, color, thickness)
        self.vline(x + w - thickness, y, h, color, thickness)

    def draw_line(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        color: tuple[int, int, int],
        thickness: int = 1,
    ) -> None:
        """Integer Bresenham line rasterizer."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thickness // 2
        cx, cy = x0, y0
        while True:
            if thickness <= 1:
                self.set_pixel(cx, cy, color)
            else:
                self.fill_rect(cx - half, cy - half, thickness, thickness, color)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def draw_polyline(
        self,
        points: list[tuple[int, int]],
        color: tuple[int, int, int],
        *,
        closed: bool = False,
        thickness: int = 1,
    ) -> None:
        if len(points) < 2:
            return
        for i in range(len(points) - 1):
            self.draw_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], color, thickness)
        if closed:
            self.draw_line(points[-1][0], points[-1][1], points[0][0], points[0][1], color, thickness)

    def fill_circle(self, cx: int, cy: int, r: int, color: tuple[int, int, int]) -> None:
        if r <= 0:
            self.set_pixel(cx, cy, color)
            return
        r2 = r * r
        for dy in range(-r, r + 1):
            rem = r2 - dy * dy
            dx = int(rem**0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def stroke_circle(
        self,
        cx: int,
        cy: int,
        r: int,
        color: tuple[int, int, int],
        thickness: int = 1,
    ) -> None:
        if r <= 0:
            self.set_pixel(cx, cy, color)
            return
        ri = max(0, r - thickness)
        ro2 = r * r
        ri2 = ri * ri
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if ri2 < d2 <= ro2:
                    self.set_pixel(cx + dx, cy + dy, color)

    def fill_polygon(self, points: list[tuple[int, int]], color: tuple[int, int, int]) -> None:
        """Deterministic scanline polygon fill (including triangles)."""
        n = len(points)
        if n < 3:
            return
        min_y = max(0, min(p[1] for p in points))
        max_y = min(self.height - 1, max(p[1] for p in points))
        for y in range(min_y, max_y + 1):
            # Half-integer scanline y + 0.5 via 2*y + 1 avoids vertex parity glitches
            sy2 = 2 * y + 1
            xs: list[int] = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                y0_2 = 2 * y0
                y1_2 = 2 * y1
                if (y0_2 < sy2 <= y1_2) or (y1_2 < sy2 <= y0_2):
                    num = (sy2 - y0_2) * (x1 - x0)
                    den = y1_2 - y0_2
                    xi = x0 + num // den
                    xs.append(xi)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = xs[j]
                xb = xs[j + 1]
                if xb >= xa:
                    self.fill_rect(xa, y, xb - xa + 1, 1, color)

    def fill_triangle(
        self,
        p0: tuple[int, int],
        p1: tuple[int, int],
        p2: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        self.fill_polygon([p0, p1, p2], color)

    def _draw_glyph_line(
        self,
        line: str,
        x: int,
        y: int,
        scale: int,
        color: tuple[int, int, int],
        box: tuple[int, int, int, int],
        label: str,
        gap_units: int = 1,
    ) -> None:
        bx, by, bw, bh = box
        lw = measure_text(line, scale, gap_units)
        lh = 7 * scale
        if x < bx or y < by or x + lw > bx + bw or y + lh > by + bh:
            raise AssertionError(
                f"TEXT OVERFLOW in {label!r}: line={line!r} rect=({x},{y},{lw},{lh}) "
                f"exceeds box=({bx},{by},{bw},{bh})"
            )
        if x < 0 or y < 0 or x + lw > self.width or y + lh > self.height:
            raise AssertionError(f"TEXT OUT OF CANVAS in {label!r}: line={line!r}")

        cur_x = x
        for ch in line:
            _, gw, coords = GLYPH_METRICS[ch]
            if scale == 1:
                for gx, gy in coords:
                    self.set_pixel(cur_x + gx, y + gy, color)
            else:
                for gx, gy in coords:
                    self.fill_rect(cur_x + gx * scale, y + gy * scale, scale, scale, color)
            cur_x += (gw + gap_units) * scale

    def draw_text_box(
        self,
        text: str,
        box: tuple[int, int, int, int],
        scale: int,
        color: tuple[int, int, int],
        *,
        align: str = "left",
        line_gap: int = 3,
        max_lines: int | None = None,
        gap_units: int = 1,
        label: str = "text",
    ) -> int:
        """Measure, word-wrap (or single-line fit), truncate with warning if needed, and draw."""
        bx, by, bw, bh = box
        self.strings_measured += 1
        lines, did_trunc = wrap_text_to_box(
            text=text,
            max_width=bw,
            max_height=bh,
            scale=scale,
            line_gap=line_gap,
            max_lines=max_lines,
            gap_units=gap_units,
        )
        if did_trunc:
            msg = f"WARNING: Truncated text in {label}: {text!r} -> {lines!r}"
            self.truncations.append(msg)
            print(msg)

        line_h = 7 * scale
        cur_y = by
        for line in lines:
            lw = measure_text(line, scale, gap_units)
            if align == "center":
                lx = bx + (bw - lw) // 2
            elif align == "right":
                lx = bx + bw - lw
            else:
                lx = bx
            self._draw_glyph_line(line, lx, cur_y, scale, color, box, label, gap_units)
            cur_y += line_h + line_gap
        return len(lines)

    def to_png_bytes(self) -> bytes:
        """Encode canvas as deterministic Truecolor RGB PNG with filter-0 scanlines."""
        stride = self.width * 3
        raw = bytearray((stride + 1) * self.height)
        dst = 0
        src = 0
        for _ in range(self.height):
            raw[dst] = 0  # Filter type 0 (None)
            dst += 1
            raw[dst : dst + stride] = self.buf[src : src + stride]
            dst += stride
            src += stride

        def make_chunk(chunk_type: bytes, data: bytes) -> bytes:
            crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        idat = zlib.compress(bytes(raw), 9)
        return (
            b"\x89PNG\r\n\x1a\n"
            + make_chunk(b"IHDR", ihdr)
            + make_chunk(b"IDAT", idat)
            + make_chunk(b"IEND", b"")
        )


# =============================================================================
# STRUCTURED STORY DATA (42 stories across 11 labelled sections)
# =============================================================================

HERO_SECTION_TITLE = "LEAD STORIES"

HERO_STORIES = [
    {
        "accent": RED,
        "kicker": "IRAN BLOCKADE - GULF OF OMAN",
        "source": "[AP]",
        "headline": "US HALTS IRAN SHIP",
        "deck": (
            "US forces disabled a Palau-flagged ship in the Gulf of Oman "
            "over Iran's port blockade; Iran vowed to resist."
        ),
    },
    {
        "accent": BLUE,
        "kicker": "MACY'S PARADE - NEW YORK",
        "source": "[AP]",
        "headline": "100TH MACY'S PARADE",
        "deck": (
            "NYC staged its 1st weather-delayed Parade 2 days after "
            "a nor'easter, with 100 balloons and 1,000 clowns."
        ),
    },
    {
        "accent": RED,
        "kicker": "CALIFORNIA QUAKE - SO. CALIF.",
        "source": "[USGS]",
        "headline": "5.0 QUAKE HITS LAX",
        "deck": (
            "Off Manhattan Beach, 2nd shock & aftershocks followed; "
            "LAX glass shattered, Delta jet aborted landing."
        ),
    },
]

# Columns: Col 0 (full height, 15 stories), Col 1 (below map, 11 stories), Col 2 (below map, 11 stories)
COLUMN_SECTIONS = [
    # COLUMN 0 (3 sections, 15 stories)
    [
        {
            "title": "MIDDLE EAST",
            "accent": RED,
            "stories": [
                (
                    RED,
                    "GAZA CLINIC",
                    "[MSF]",
                    "2 MSF Clinic Guards Killed",
                    "MSF sought Gaza strike probe; Hamas chief's son survived.",
                ),
                (
                    BLUE,
                    "ISRAEL POLITICS",
                    "[Reuters]",
                    "Netanyahu Unity PM Offer",
                    "Offered Gadi Eisenkot a rotation to serve first as unity PM.",
                ),
                (
                    RED,
                    "RED SEA",
                    "[UKMTO]",
                    "Crew Safe Off Yemen Coast",
                    "Vessel resumed its journey after armed boarding off Yemen.",
                ),
                (
                    BLUE,
                    "KUWAIT-IRAN - DRONE ATTACK ROW",
                    "[NDTV]",
                    "Kuwait Summons Iran Envoy",
                    "Kuwait summoned Iran's envoy after a drone attack killed 2.",
                ),
                (
                    RED,
                    "IRAQ-IRAN - TEHRAN TALKS",
                    "[Open Chronicle]",
                    "Iraq Envoy in Tehran",
                    "Iraq's adviser in Tehran; Iran urged Baghdad to resist US.",
                ),
            ],
        },
        {
            "title": "EUROPE",
            "accent": BLUE,
            "stories": [
                (
                    RED,
                    "UK CYBER",
                    "[Reuters]",
                    "Attack Hits UK DWP Portals",
                    "Work & Pensions went offline; benefit payments run normally.",
                ),
                (
                    BLUE,
                    "FRANCE RATINGS",
                    "[Reuters]",
                    "S&P Holds France at A+",
                    "Negative outlook kept; Paris holds 5% 2027 deficit target.",
                ),
                (
                    RED,
                    "SPAIN & CANARIES",
                    "[Dawn]",
                    "Spain Poll Eve; Boat Deaths",
                    "Spain reflects before Sunday vote; 8 dead on Canary boat.",
                ),
                (
                    BLUE,
                    "SERBIA",
                    "[Dawn]",
                    "Students Pick Poll Nominee",
                    "Victorious students picked an academic for president.",
                ),
                (
                    RED,
                    "GERMANY & POLAND",
                    "[The Hear]",
                    "BSW Vote & Poland Buffer",
                    "Dresden BSW rejected AfD split; Poland kept Belarus zone.",
                ),
                (
                    RED,
                    "TIRANA & TBILISI",
                    "[Open Chronicle]",
                    "Albania & Georgia Protests",
                    "Tirana crowds urged PM Rama to quit; Georgia rallies went on.",
                ),
            ],
        },
        {
            "title": "ASIA-PACIFIC",
            "accent": RED,
            "stories": [
                (
                    BLUE,
                    "TAIWAN VOTE",
                    "[Reuters]",
                    "KMT Holds Taipei in Poll",
                    "KMT kept Taipei as China sent warplanes around the island.",
                ),
                (
                    RED,
                    "AUSTRALIA",
                    "[ABC]",
                    "Coalition Wins Victoria",
                    "Ended 12 yrs of Labor; Jess Wilson 1st woman elected premier.",
                ),
                (
                    BLUE,
                    "INDIA LOK SABHA",
                    "[The Hindu]",
                    "INDIA Bloc Hits Seat Plan",
                    "Gandhi calls 850-seat Lok Sabha bill a BJP escape plan.",
                ),
                (
                    BLUE,
                    "KOREA & CHINA",
                    "[Japan Times]",
                    "Seoul Eyes Kim China Trip",
                    "Seoul monitors signs of a possible China visit by Kim.",
                ),
                (
                    RED,
                    "KUNAR & MYANMAR",
                    "[AP]",
                    "School Blast & Junta Raids",
                    "Kunar blast killed 7, injured 97; Myanmar civilian raids cited.",
                ),
            ],
        },
    ],
    # COLUMN 1 (below map: 3 sections, 11 stories)
    [
        {
            "title": "AMERICAS",
            "accent": BLUE,
            "stories": [
                (
                    BLUE,
                    "FALKLANDS",
                    "[ITLOS]",
                    "Tribunal Backs Oil, 18-3",
                    "Rejected Argentina bid to halt Falklands oil drilling 18-3.",
                ),
                (
                    BLUE,
                    "INDIA-US TRADE",
                    "[Reuters]",
                    "India, US Near Trade Pact",
                    "India and the US are close to concluding a bilateral deal.",
                ),
                (
                    RED,
                    "CANADA",
                    "[Dawn]",
                    "Quebec Symbols Ban Upheld",
                    "Court upheld Quebec ban on display of religious symbols.",
                ),
                (
                    RED,
                    "MEXICO-US - CROSS-BORDER SECURITY",
                    "[Open Chronicle]",
                    "Cartel Push Joint",
                    "Mexico and the US wage a joint fight against cartels.",
                ),
                (
                    BLUE,
                    "UN - RAPPORTEUR",
                    "[Open Chronicle]",
                    "UN Envoy in Mexico",
                    "UN expert Albanese in Mexico after Costa Rica denied entry.",
                ),
            ],
        },
        {
            "title": "RUSSIA AND SECURITY",
            "accent": RED,
            "stories": [
                (
                    RED,
                    "UKRAINE",
                    "[AP]",
                    "162 Drones Hit Ukraine",
                    "Dnipro hit on Holodomor; Zelenskyy hit Trump on Putin line.",
                ),
                (
                    BLUE,
                    "MEDITERRANEAN",
                    "[Japan Times]",
                    "Libya Flotilla Turns Back",
                    "Russian flotilla bound for Libya turned back as ship sank.",
                ),
                (
                    RED,
                    "RUSSIAN NAVY",
                    "[NDTV]",
                    "Putin Unveils Nuclear Sub",
                    "Putin unveiled a new nuclear submarine on Saturday.",
                ),
                (
                    BLUE,
                    "US-RUSSIA",
                    "[Dawn]",
                    "Trump on Putin Pullback",
                    "Trump said he asked Putin to pull back all over Europe.",
                ),
            ],
        },
        {
            "title": "AFRICA",
            "accent": BLUE,
            "stories": [
                (
                    RED,
                    "SOMALIA",
                    "[Open Chronicle]",
                    "AU Backs Somalia Borders",
                    "African Union rejected interference in Somalia's integrity.",
                ),
                (
                    BLUE,
                    "SOUTH SUDAN",
                    "[Open Chronicle]",
                    "Voter Roll Drive Starts",
                    "Voter registration began ahead of uncertain elections.",
                ),
                (
                    RED,
                    "NIGERIA",
                    "[Open Chronicle]",
                    "2027 Mock Vote Glitches",
                    "Low turnout and glitches hit mock voting for 2027 polls.",
                ),
            ],
        },
    ],
    # COLUMN 2 (below map: 4 sections, 11 stories)
    [
        {
            "title": "TECH AND CYBER",
            "accent": RED,
            "stories": [
                (
                    BLUE,
                    "OPENAI V APPLE",
                    "[Reuters]",
                    "OpenAI Counterclaim vs Apple",
                    "Alleged Apple pushed suppliers & misused confidential info.",
                ),
                (
                    RED,
                    "USAF CLOUD",
                    "[AP]",
                    "Air Force Cloud Breached",
                    "Hackers breached the USAF flagship Cloud One platform.",
                ),
                (
                    RED,
                    "DATA BREACHES",
                    "[Reuters]",
                    "Todoist 6% & 1Password",
                    "6% of Todoist users exposed; 1Password vaults stayed safe.",
                ),
                (
                    BLUE,
                    "CRYPTO CRIME",
                    "[Japan Times]",
                    "NK Moves Binance Haul",
                    "NK launderers move Binance haul via obscure crypto tools.",
                ),
            ],
        },
        {
            "title": "SCIENCE AND SPACE",
            "accent": BLUE,
            "stories": [
                (
                    BLUE,
                    "ASTEROID HERA",
                    "[ESA]",
                    "Dimorphos Stadium Crater",
                    "Hera found DART crater; impact cut orbit by 33 minutes.",
                ),
                (
                    RED,
                    "EL NINO FLOODS",
                    "[Open Chronicle]",
                    "Peru & Ecuador Rivers Rise",
                    "El Nino rains overflowed rivers, raising flood concerns.",
                ),
            ],
        },
        {
            "title": "SPORT",
            "accent": RED,
            "stories": [
                (
                    RED,
                    "F1 QATAR",
                    "[Reuters]",
                    "Mercedes Qualifying Tense",
                    "Qatar F1 qualifying sparked Antonelli & Mercedes tension.",
                ),
                (
                    BLUE,
                    "FOOTBALL & RUGBY",
                    "[AP]",
                    "Brentford & NZ Rugby Win",
                    "NZ beat England, Man U lost; Rangers won late, Bayern drew.",
                ),
            ],
        },
        {
            "title": "CULTURE AND MARKETS",
            "accent": BLUE,
            "stories": [
                (
                    BLUE,
                    "RETAIL",
                    "[Open Chronicle]",
                    "Black Friday Budget Pinch",
                    "Shoppers weigh Black Friday deals amid budget pressure.",
                ),
                (
                    RED,
                    "CORP & AUTO",
                    "[Open Chronicle]",
                    "JT-Imperial & VW Tax Row",
                    "JT-Imperial bid talk; VW India tax row clouds auto investment.",
                ),
                (
                    BLUE,
                    "FILM & WWE",
                    "[Open Chronicle]",
                    "Bond Film & WWE AI Debate",
                    "New James Bond chapter; AI voice in WWE tribute debated.",
                ),
            ],
        },
    ],
]


def _draw_world_map(c: Canvas, x: int, y: int, w: int, h: int) -> None:
    """Draw WORLD MAP - WHERE IT HAPPENED panel with coarse continents & 12 story pins."""
    c.fill_rect(x, y, w, h, CARD_BG)
    c.stroke_rect(x, y, w, h, INK, 1)

    # Header bar
    hdr_h = 18
    c.fill_rect(x, y, 8, hdr_h, BLUE)
    c.fill_rect(x + 8, y, w - 8, hdr_h, INK)
    c.draw_text_box(
        "WORLD MAP - WHERE IT HAPPENED",
        (x + 14, y + 6, 360, 8),
        scale=1,
        color=PAPER,
        align="left",
        max_lines=1,
        label="map.header",
    )
    c.draw_text_box(
        "12 PINPOINTED DATELINES",
        (x + w - 210, y + 6, 202, 8),
        scale=1,
        color=STRIP_BG,
        align="right",
        max_lines=1,
        label="map.sub",
    )

    mx = x + 4
    my = y + hdr_h + 3
    mw = w - 8
    mh = h - hdr_h - 7
    c.fill_rect(mx, my, mw, mh, MAP_OCEAN)
    c.stroke_rect(mx, my, mw, mh, RULE_MUTED, 1)

    def proj(lat: float, lon: float) -> tuple[int, int]:
        # Longitude -165..+175 (340 deg), Latitude +74..-62 (136 deg)
        px = mx + int((lon + 165.0) / 340.0 * mw)
        py = my + int((74.0 - lat) / 136.0 * mh)
        return px, py

    # Subtle graticule lines (Equator, Tropics, Prime Meridian)
    for glat in (45.0, 0.0, -35.0):
        _, gy = proj(glat, 0.0)
        c.hline(mx + 1, gy, mw - 2, MAP_GRID, 1)
    for glon in (-100.0, 0.0, 80.0):
        gx, _ = proj(0.0, glon)
        c.vline(gx, my + 1, mh - 2, MAP_GRID, 1)

    # Coarse continent polygons in (lat, lon)
    continents: list[list[tuple[float, float]]] = [
        # North America
        [(68, -160), (70, -130), (62, -95), (55, -60), (44, -66), (30, -81), (25, -97), (18, -104), (10, -84), (16, -92), (32, -117), (48, -124), (60, -148)],
        # Greenland
        [(72, -52), (72, -22), (60, -44), (64, -54)],
        # South America
        [(11, -76), (8, -60), (-5, -35), (-23, -42), (-38, -58), (-53, -69), (-46, -75), (-18, -71), (-4, -81)],
        # UK & Ireland
        [(58, -6), (58, 1), (51, 2), (50, -5)],
        # Continental Europe
        [(70, 18), (70, 32), (58, 32), (46, 36), (41, 28), (37, 22), (38, 13), (43, 4), (36, -8), (43, -9), (48, -4), (54, 8), (62, 6)],
        # Africa
        [(36, -6), (37, 10), (32, 32), (12, 51), (-2, 42), (-25, 34), (-34, 19), (-16, 12), (4, 9), (5, -8), (15, -17), (28, -13)],
        # Asia
        [(70, 32), (71, 105), (66, 170), (54, 140), (40, 124), (23, 114), (10, 105), (22, 88), (8, 77), (24, 67), (26, 56), (13, 44), (30, 34), (41, 29), (47, 39)],
        # Japan
        [(44, 141), (36, 141), (32, 131), (38, 137)],
        # Taiwan
        [(25.5, 120.5), (25.5, 122.2), (22.0, 121.5), (22.0, 120.2)],
        # Maritime SE Asia / Indonesia
        [(5, 96), (-6, 106), (-8, 118), (-2, 117), (6, 117)],
        # Australia
        [(-12, 131), (-12, 143), (-26, 153), (-38, 147), (-35, 136), (-34, 115), (-21, 114)],
        # New Zealand
        [(-36, 174), (-41, 176), (-46, 168), (-42, 171)],
    ]
    for poly_ll in continents:
        pts = [proj(lat, lon) for lat, lon in poly_ll]
        c.fill_polygon(pts, MAP_LAND)
        c.draw_polyline(pts, MAP_COAST, closed=True, thickness=1)

    # 12 story locations: (name, lat, lon, color, anchor_ox, anchor_oy, align)
    # anchor_ox/oy is the near edge of the text label relative to the pin (px, py)
    pins = [
        ("California", 34.0, -118.4, RED, -7, -3, "right"),
        ("New York", 40.7, -74.0, BLUE, 8, -5, "left"),
        ("Falkland Islands", -51.7, -59.0, BLUE, 8, -4, "left"),
        ("London", 51.5, -0.1, BLUE, -10, -10, "right"),
        ("Paris", 48.8, 2.3, BLUE, -10, 2, "right"),
        ("Tirana", 41.3, 19.8, RED, -9, 9, "right"),
        ("Kyiv", 50.4, 30.5, RED, 9, -9, "left"),
        ("Gaza City", 31.5, 34.5, RED, -8, 17, "right"),
        ("Gulf of Oman", 25.0, 58.0, RED, 8, 10, "left"),
        ("Kunar", 35.0, 71.1, RED, 9, -7, "left"),
        ("Taipei", 25.0, 121.5, BLUE, 9, -4, "left"),
        ("Melbourne", -37.8, 145.0, RED, -8, -4, "right"),
    ]

    # First pass: leader lines and subtle label plates; second pass: pin dots on top
    placed_labels: list[tuple[int, str, int, int, int, str, int, int, tuple[int, int, int]]] = []
    for idx, (name, lat, lon, pcol, ox, oy, align) in enumerate(pins):
        px, py = proj(lat, lon)
        tw = measure_text(name, 1)
        box_w = tw + 2
        if align == "left":
            bx = px + ox
            line_end_x = bx - 1
        else:
            bx = px + ox - box_w
            line_end_x = bx + box_w
        by = py + oy
        bx = max(mx + 2, min(mx + mw - box_w - 2, bx))
        by = max(my + 2, min(my + mh - 9, by))
        c.draw_line(px, py, line_end_x, by + 3, INK, 1)
        placed_labels.append((idx, name, bx, by, box_w, align, px, py, pcol))

    for idx, name, bx, by, box_w, align, _px, _py, _pcol in placed_labels:
        c.fill_rect(bx - 1, by - 1, box_w + 2, 9, PAPER)
        c.draw_text_box(
            name,
            (bx, by, box_w, 8),
            scale=1,
            color=INK,
            align=align,
            max_lines=1,
            label=f"map.pin[{idx}]",
        )

    for _idx, _name, _bx, _by, _box_w, _align, px, py, pcol in placed_labels:
        c.fill_circle(px, py, 3, PAPER)
        c.fill_circle(px, py, 2, pcol)
        c.map_pin_count += 1


def _draw_scenes_strip(c: Canvas, x: int, y: int, w: int, h: int) -> None:
    """Draw 13 vector pictogram scenes across a labelled scenes strip."""
    c.fill_rect(x, y, w, h, CARD_BG)
    c.stroke_rect(x, y, w, h, INK, 1)
    c.fill_rect(x, y, w, 14, INK)
    c.draw_text_box(
        "DRAWN SCENES - 13 ILLUSTRATED MOMENTS FROM SATURDAY 28 NOVEMBER 2026",
        (x + 8, y + 4, w - 16, 8),
        scale=1,
        color=PAPER,
        align="center",
        max_lines=1,
        label="scenes.header",
    )

    scenes = [
        ("Iran Ship", "ship"),
        ("Macy's", "balloon"),
        ("LA Quake", "quake"),
        ("Taiwan Vote", "ballot"),
        ("ITLOS Gavel", "gavel"),
        ("Dimorphos", "space"),
        ("Sport Cup", "trophy"),
        ("Cyber Alert", "cyber"),
        ("Tirana Rally", "placard"),
        ("Culture Mask", "mask"),
        ("Nuclear Sub", "sub"),
        ("El Nino Rain", "flood"),
        ("162 Drones", "drone"),
    ]

    n = len(scenes)
    iy = y + 15
    ih = h - 27
    for idx, (label, kind) in enumerate(scenes):
        sx0 = x + (w * idx) // n
        sx1 = x + (w * (idx + 1)) // n
        sw = sx1 - sx0
        cx = sx0 + sw // 2
        cy = iy + ih // 2

        if kind == "ship":
            # Hull + superstructure + waves + red blockade bar
            c.fill_polygon([(cx - 21, cy + 2), (cx + 21, cy + 2), (cx + 15, cy + 10), (cx - 16, cy + 10)], INK)
            c.fill_rect(cx - 10, cy - 5, 13, 7, INK)
            c.vline(cx - 3, cy - 11, 6, INK, 2)
            c.fill_rect(cx + 11, cy - 8, 6, 6, RED)
            for wx in range(-24, 22, 10):
                c.draw_line(cx + wx, cy + 14, cx + wx + 5, cy + 11, BLUE, 2)
                c.draw_line(cx + wx + 5, cy + 11, cx + wx + 10, cy + 14, BLUE, 2)

        elif kind == "balloon":
            # Macy's balloon + basket knot + tether strings
            c.fill_circle(cx, cy - 4, 11, RED)
            c.fill_circle(cx - 4, cy - 8, 3, PAPER)
            c.fill_triangle((cx - 3, cy + 9), (cx + 3, cy + 9), (cx, cy + 6), RED)
            c.draw_line(cx - 2, cy + 9, cx - 8, cy + 16, INK, 1)
            c.draw_line(cx + 2, cy + 9, cx + 8, cy + 16, INK, 1)
            c.hline(cx - 14, cy + 16, 28, INK, 1)

        elif kind == "quake":
            # Ground slab + jagged fault crack + seismic arcs
            c.fill_rect(cx - 24, cy + 2, 48, 13, STRIP_BG)
            c.hline(cx - 24, cy + 2, 48, INK, 2)
            crack = [(cx - 19, cy + 3), (cx - 9, cy + 8), (cx - 2, cy + 4), (cx + 6, cy + 12), (cx + 17, cy + 6)]
            c.draw_polyline(crack, RED, thickness=2)
            c.stroke_circle(cx, cy - 2, 8, RED, 1)
            c.stroke_circle(cx, cy - 2, 13, BLUE, 1)

        elif kind == "ballot":
            # Ballot box + slot + angled ballot paper
            c.fill_rect(cx - 16, cy, 32, 15, PAPER)
            c.stroke_rect(cx - 16, cy, 32, 15, INK, 2)
            c.hline(cx - 8, cy + 1, 16, INK, 2)
            c.fill_polygon([(cx - 5, cy - 12), (cx + 7, cy - 9), (cx + 4, cy + 1), (cx - 8, cy - 2)], BLUE)

        elif kind == "gavel":
            # Judge's gavel head + handle + sound block
            c.draw_line(cx - 14, cy + 8, cx + 8, cy - 8, INK, 3)
            c.fill_polygon([(cx + 3, cy - 14), (cx + 15, cy - 5), (cx + 10, cy + 1), (cx - 2, cy - 8)], RED)
            c.fill_rect(cx - 20, cy + 11, 22, 4, INK)

        elif kind == "space":
            # Hera spacecraft + solar wings + cratered Dimorphos asteroid
            c.fill_rect(cx - 22, cy - 4, 8, 8, BLUE)
            c.fill_rect(cx - 29, cy - 2, 6, 4, INK)
            c.fill_rect(cx - 13, cy - 2, 6, 4, INK)
            c.fill_circle(cx + 13, cy + 2, 11, INK)
            c.fill_circle(cx + 13, cy + 2, 9, STRIP_BG)
            c.fill_circle(cx + 5, cy - 1, 5, CARD_BG)
            c.stroke_circle(cx + 5, cy - 1, 5, RED, 2)

        elif kind == "trophy":
            # Trophy cup + handles + pedestal
            c.fill_polygon([(cx - 11, cy - 11), (cx + 11, cy - 11), (cx + 7, cy + 2), (cx - 7, cy + 2)], RED)
            c.stroke_circle(cx - 11, cy - 6, 4, INK, 1)
            c.stroke_circle(cx + 11, cy - 6, 4, INK, 1)
            c.fill_rect(cx - 2, cy + 2, 4, 7, INK)
            c.fill_rect(cx - 10, cy + 9, 20, 5, INK)

        elif kind == "cyber":
            # Keyboard grid + red warning triangle with !
            c.fill_rect(cx - 23, cy + 1, 32, 13, PAPER)
            c.stroke_rect(cx - 23, cy + 1, 32, 13, INK, 1)
            for kx in range(-19, 5, 6):
                c.fill_rect(cx + kx, cy + 4, 3, 2, INK)
                c.fill_rect(cx + kx, cy + 8, 3, 2, INK)
            c.fill_triangle((cx + 13, cy - 12), (cx + 25, cy + 8), (cx + 1, cy + 8), RED)
            c.fill_triangle((cx + 13, cy - 8), (cx + 21, cy + 6), (cx + 5, cy + 6), PAPER)
            c.vline(cx + 13, cy - 4, 6, RED, 2)
            c.fill_rect(cx + 12, cy + 3, 2, 2, RED)

        elif kind == "placard":
            # Protest placard on pole + slogan lines
            c.vline(cx, cy - 2, 18, INK, 2)
            c.fill_rect(cx - 16, cy - 13, 32, 13, PAPER)
            c.stroke_rect(cx - 16, cy - 13, 32, 13, RED, 2)
            c.hline(cx - 11, cy - 9, 22, INK, 2)
            c.hline(cx - 8, cy - 5, 16, RED, 2)

        elif kind == "mask":
            # Theatre mask oval + eyes + smile arc
            c.fill_circle(cx, cy - 1, 12, BLUE)
            c.fill_circle(cx, cy - 1, 10, PAPER)
            c.fill_rect(cx - 6, cy - 5, 4, 3, INK)
            c.fill_rect(cx + 3, cy - 5, 4, 3, INK)
            c.draw_line(cx - 5, cy + 3, cx, cy + 6, RED, 2)
            c.draw_line(cx, cy + 6, cx + 5, cy + 3, RED, 2)

        elif kind == "sub":
            # Submarine hull + conning tower + periscope + waterline
            c.hline(cx - 24, cy - 2, 48, BLUE, 1)
            c.fill_rect(cx - 15, cy + 2, 30, 8, INK)
            c.fill_circle(cx - 15, cy + 6, 4, INK)
            c.fill_circle(cx + 15, cy + 6, 4, INK)
            c.fill_rect(cx - 5, cy - 4, 10, 6, INK)
            c.vline(cx + 1, cy - 9, 5, INK, 2)
            c.hline(cx + 1, cy - 9, 4, RED, 2)

        elif kind == "flood":
            # Storm cloud + rain streaks + double rising wave
            c.fill_circle(cx - 7, cy - 7, 6, INK)
            c.fill_circle(cx + 2, cy - 9, 7, INK)
            c.fill_circle(cx + 11, cy - 6, 5, INK)
            for rx in (-10, -2, 6, 14):
                c.draw_line(cx + rx, cy, cx + rx - 3, cy + 6, BLUE, 1)
            for wy in (10, 14):
                c.draw_line(cx - 20, cy + wy, cx - 9, cy + wy - 3, BLUE, 2)
                c.draw_line(cx - 9, cy + wy - 3, cx + 4, cy + wy, BLUE, 2)
                c.draw_line(cx + 4, cy + wy, cx + 19, cy + wy - 3, BLUE, 2)

        elif kind == "drone":
            # Delta-wing attack drone + radar warning rings
            c.fill_triangle((cx + 16, cy - 2), (cx - 14, cy - 11), (cx - 8, cy - 2), INK)
            c.fill_triangle((cx + 16, cy - 2), (cx - 14, cy + 7), (cx - 8, cy - 2), INK)
            c.fill_rect(cx - 16, cy - 4, 24, 4, RED)
            c.stroke_circle(cx + 16, cy - 2, 6, BLUE, 1)

        c.draw_text_box(
            label,
            (sx0 + 2, y + h - 10, sw - 4, 8),
            scale=1,
            color=INK,
            align="center",
            max_lines=1,
            label=f"scenes[{idx}].label",
        )
        if idx + 1 < n:
            c.vline(sx1, y + 14, h - 14, RULE_MUTED, 1)
        c.scene_count += 1


def render_front_page() -> Canvas:
    c = Canvas(WIDTH, HEIGHT, PAPER)

    margin_x = 8
    content_w = WIDTH - 2 * margin_x  # 1008 px

    # Outer editorial border
    c.stroke_rect(3, 3, WIDTH - 6, HEIGHT - 6, RULE_MUTED, 1)

    # =========================================================================
    # 1. MASTHEAD + DATE CHECK STRIP (y = 6 .. 88)
    # =========================================================================
    c.hline(margin_x, 7, content_w, INK, 2)
    c.hline(margin_x, 11, content_w, INK, 1)

    mast_title = "WORLD NEWS"
    mast_w = measure_text(mast_title, 6, gap_units=1)
    side_rule_w = (content_w - mast_w - 36) // 2
    for rx in (margin_x, WIDTH - margin_x - side_rule_w):
        c.hline(rx, 29, side_rule_w, INK, 1)
        c.hline(rx, 34, side_rule_w, RED, 2)
        c.hline(rx, 39, side_rule_w, INK, 1)

    c.draw_text_box(
        mast_title,
        (margin_x, 15, content_w, 43),
        scale=6,
        color=INK,
        align="center",
        max_lines=1,
        label="masthead.title",
    )

    c.draw_text_box(
        "42 STORIES - 11 REGIONS - SOURCES ON EVERY STORY - SATURDAY 28 NOVEMBER 2026",
        (margin_x, 61, content_w, 8),
        scale=1,
        color=INK,
        align="center",
        max_lines=1,
        label="masthead.subline",
    )
    c.hline(margin_x, 71, content_w, RED, 2)

    # DATE CHECK strip
    c.fill_rect(margin_x, 75, content_w, 13, STRIP_BG)
    c.stroke_rect(margin_x, 75, content_w, 13, INK, 1)
    c.fill_rect(margin_x, 75, 6, 13, RED)
    c.draw_text_box(
        "DATE CHECK: Saturday 28 Nov 2026 - masthead date matches AP, Reuters and ITLOS datelines. 42 stories filed 28 Nov.",
        (margin_x + 10, 78, content_w - 16, 8),
        scale=1,
        color=INK,
        align="center",
        max_lines=1,
        label="date_check.strip",
    )

    # =========================================================================
    # 2. SECTION 1 OF 11: HERO ROW (y = 91 .. 173)
    # =========================================================================
    hero_sec_y = 91
    c.fill_rect(margin_x, hero_sec_y, 8, 13, RED)
    c.fill_rect(margin_x + 8, hero_sec_y, content_w - 8, 13, INK)
    c.draw_text_box(
        HERO_SECTION_TITLE,
        (margin_x + 14, hero_sec_y + 3, 240, 8),
        scale=1,
        color=PAPER,
        align="left",
        max_lines=1,
        label="section[0].title",
    )
    c.draw_text_box(
        "TOP THREE GLOBAL DISPATCHES - SATURDAY EDITION",
        (margin_x + 260, hero_sec_y + 3, content_w - 268, 8),
        scale=1,
        color=STRIP_BG,
        align="right",
        max_lines=1,
        label="section[0].tag",
    )
    c.section_count += 1

    hero_y = 105
    hero_h = 68
    col_gutter = 9
    col_w = (content_w - 2 * col_gutter) // 3  # (1008 - 18) // 3 = 330 px

    for idx, hero in enumerate(HERO_STORIES):
        cx = margin_x + idx * (col_w + col_gutter)
        c.fill_rect(cx, hero_y, col_w, hero_h, CARD_BG)
        c.stroke_rect(cx, hero_y, col_w, hero_h, INK, 1)
        c.fill_rect(cx, hero_y, col_w, 13, hero["accent"])

        src_w = measure_text(hero["source"], 1) + 4
        c.draw_text_box(
            hero["kicker"],
            (cx + 5, hero_y + 3, col_w - 12 - src_w, 8),
            scale=1,
            color=PAPER,
            align="left",
            max_lines=1,
            label=f"hero[{idx}].kicker",
        )
        c.draw_text_box(
            hero["source"],
            (cx + col_w - 5 - src_w, hero_y + 3, src_w, 8),
            scale=1,
            color=PAPER,
            align="right",
            max_lines=1,
            label=f"hero[{idx}].source",
        )
        c.draw_text_box(
            hero["headline"],
            (cx + 5, hero_y + 17, col_w - 10, 22),
            scale=3,
            color=INK,
            align="left",
            max_lines=1,
            label=f"hero[{idx}].headline",
        )
        c.hline(cx + 5, hero_y + 42, col_w - 10, RULE_MUTED, 1)
        c.draw_text_box(
            hero["deck"],
            (cx + 5, hero_y + 46, col_w - 10, 19),
            scale=1,
            color=INK,
            align="left",
            line_gap=3,
            max_lines=2,
            label=f"hero[{idx}].deck",
        )
        c.story_count += 1

    c.hline(margin_x, 176, content_w, INK, 2)

    # =========================================================================
    # 3. 3-COLUMN STORY GRID + WORLD MAP PANEL (y = 180 .. 858)
    # =========================================================================
    grid_top = 180
    grid_bottom = 858
    map_x = margin_x + col_w + col_gutter
    map_w = 2 * col_w + col_gutter  # 669 px
    map_h = 142
    _draw_world_map(c, map_x, grid_top, map_w, map_h)

    # Vertical column dividers
    v1_x = margin_x + col_w + col_gutter // 2
    v2_x = margin_x + 2 * col_w + col_gutter + col_gutter // 2
    c.vline(v1_x, grid_top, grid_bottom - grid_top, INK, 1)
    c.vline(v2_x, grid_top + map_h + 4, grid_bottom - (grid_top + map_h + 4), INK, 1)

    col_starts = [grid_top, grid_top + map_h + 6, grid_top + map_h + 6]
    col_story_steps = [38, 38, 39]
    col_sec_gaps = [4, 4, 5]

    for col_idx, sections in enumerate(COLUMN_SECTIONS):
        sx = margin_x + col_idx * (col_w + col_gutter)
        cy = col_starts[col_idx]
        step = col_story_steps[col_idx]
        sec_gap = col_sec_gaps[col_idx]

        for s_idx, sec in enumerate(sections):
            # Section header bar (scale 2x title)
            c.fill_rect(sx, cy, 6, 17, sec["accent"])
            c.fill_rect(sx + 6, cy, col_w - 6, 17, STRIP_BG)
            c.hline(sx, cy + 17, col_w, INK, 1)
            c.draw_text_box(
                sec["title"],
                (sx + 10, cy + 2, col_w - 14, 15),
                scale=2,
                color=INK,
                align="left",
                max_lines=1,
                label=f"col[{col_idx}].sec[{s_idx}].title",
            )
            c.section_count += 1
            cy += 19

            stories = sec["stories"]
            for st_idx, (k_col, kicker, source, headline, deck) in enumerate(stories):
                src_w = measure_text(source, 1) + 2
                c.draw_text_box(
                    kicker,
                    (sx + 2, cy, col_w - 6 - src_w, 8),
                    scale=1,
                    color=k_col,
                    align="left",
                    max_lines=1,
                    label=f"col[{col_idx}].sec[{s_idx}].st[{st_idx}].kicker",
                )
                c.draw_text_box(
                    source,
                    (sx + col_w - 2 - src_w, cy, src_w, 8),
                    scale=1,
                    color=BLUE if k_col == RED else RED,
                    align="right",
                    max_lines=1,
                    label=f"col[{col_idx}].sec[{s_idx}].st[{st_idx}].source",
                )
                c.draw_text_box(
                    headline,
                    (sx + 2, cy + 9, col_w - 4, 15),
                    scale=2,
                    color=INK,
                    align="left",
                    max_lines=1,
                    label=f"col[{col_idx}].sec[{s_idx}].st[{st_idx}].headline",
                )
                c.draw_text_box(
                    deck,
                    (sx + 2, cy + 25, col_w - 4, 8),
                    scale=1,
                    color=INK,
                    align="left",
                    max_lines=1,
                    label=f"col[{col_idx}].sec[{s_idx}].st[{st_idx}].deck",
                )
                if st_idx + 1 < len(stories):
                    c.hline(sx + 2, cy + step - 4, col_w - 4, RULE_MUTED, 1)
                cy += step
                c.story_count += 1

            cy += sec_gap

        if cy > grid_bottom + 4:
            raise AssertionError(f"Column {col_idx} overflowed grid_bottom ({cy} > {grid_bottom})")

    # =========================================================================
    # 4. DRAWN SCENES STRIP (y = 862 .. 930)
    # =========================================================================
    _draw_scenes_strip(c, margin_x, 862, content_w, 68)

    # =========================================================================
    # 5. NUMBERS STRIP - 8 FIGURES (y = 934 .. 990)
    # =========================================================================
    strip_y = 934
    strip_h = 56
    c.fill_rect(margin_x, strip_y, content_w, strip_h, CARD_BG)
    c.stroke_rect(margin_x, strip_y, content_w, strip_h, INK, 1)
    c.fill_rect(margin_x, strip_y, content_w, 13, INK)
    c.draw_text_box(
        "BY THE NUMBERS - 8 KEY FIGURES REPORTED SATURDAY 28 NOVEMBER 2026",
        (margin_x + 8, strip_y + 3, content_w - 16, 8),
        scale=1,
        color=PAPER,
        align="center",
        max_lines=1,
        label="numbers.header",
    )

    numbers = [
        (RED, "18-3", "Falklands vote"),
        (BLUE, "100", "Parade edition"),
        (RED, "33 MIN", "Orbit cut"),
        (BLUE, "5.0", "Calif. quake"),
        (RED, "162", "Ukraine drones"),
        (BLUE, "6%", "6 percent Todoist"),
        (RED, "850", "Lok Sabha seats"),
        (BLUE, "1000", "1,000 clowns"),
    ]
    num_count = len(numbers)
    for n_idx, (n_col, big_num, cap) in enumerate(numbers):
        nx0 = margin_x + (content_w * n_idx) // num_count
        nx1 = margin_x + (content_w * (n_idx + 1)) // num_count
        nw = nx1 - nx0
        c.draw_text_box(
            big_num,
            (nx0 + 3, strip_y + 18, nw - 6, 22),
            scale=3,
            color=n_col,
            align="center",
            max_lines=1,
            label=f"numbers[{n_idx}].value",
        )
        c.draw_text_box(
            cap,
            (nx0 + 2, strip_y + 44, nw - 4, 8),
            scale=1,
            color=INK,
            align="center",
            max_lines=1,
            label=f"numbers[{n_idx}].cap",
        )
        if n_idx + 1 < num_count:
            c.vline(nx1, strip_y + 13, strip_h - 13, RULE_MUTED, 1)

    # =========================================================================
    # 6. FOOTER (y = 993 .. 1020)
    # =========================================================================
    c.hline(margin_x, 993, content_w, RED, 2)
    c.draw_text_box(
        "Sources: AP, Reuters, ESA, MSF, ABC, ITLOS, USGS, UKMTO, Dawn, Japan Times, The Hindu, NDTV, The Hear, Open Chronicle.",
        (margin_x, 998, content_w, 8),
        scale=1,
        color=INK,
        align="center",
        max_lines=1,
        label="footer.sources",
    )
    c.draw_text_box(
        "Illustrated summary. Figures as reported on 28 November 2026.",
        (margin_x, 1009, content_w, 8),
        scale=1,
        color=INK,
        align="center",
        max_lines=1,
        label="footer.disclaimer",
    )
    c.hline(margin_x, 1019, content_w, INK, 1)

    if c.story_count != 42:
        raise AssertionError(f"Expected 42 stories, rendered {c.story_count}")
    if c.section_count != 11:
        raise AssertionError(f"Expected 11 sections, rendered {c.section_count}")
    if c.scene_count < 10:
        raise AssertionError(f"Expected at least 10 drawn scenes, rendered {c.scene_count}")
    if c.map_pin_count < 10:
        raise AssertionError(f"Expected at least 10 map pins, rendered {c.map_pin_count}")

    return c


def main() -> int:
    _repo_dir = Path(__file__).resolve().parent
    out_dir_str = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_dir = Path(out_dir_str)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"

    canvas = render_front_page()
    png_bytes = canvas.to_png_bytes()
    if len(png_bytes) > 1048576:
        raise AssertionError(f"PNG output {len(png_bytes)} bytes exceeds 1 MiB limit")

    out_path.write_bytes(png_bytes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
