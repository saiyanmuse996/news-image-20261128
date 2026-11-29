#!/usr/bin/env python3
"""Generate a deterministic 1024x1024 PNG newspaper front page for 28 Nov 2026."""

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

# Embedded 5x7 bitmap font covering A-Z, a-z, 0-9, space, and . , ; : ! ? - ' " / ( ) & % + =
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
    # Punctuation . , ; : ! ? - ' " / ( ) & % + =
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
        " .,;:!?-'\"/()&%+="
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
    """Pure-Python RGB rasterizer with box-checked typography and PNG encoding."""

    def __init__(self, width: int, height: int, bg: tuple[int, int, int]) -> None:
        self.width = width
        self.height = height
        row_bytes = bytes(bg) * width
        self.buf = bytearray(row_bytes * height)
        self.strings_measured = 0
        self.truncations: list[str] = []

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


def render_front_page() -> Canvas:
    c = Canvas(WIDTH, HEIGHT, PAPER)

    margin_x = 10
    content_w = WIDTH - 2 * margin_x  # 1004 px

    # Outer editorial border hairline
    c.stroke_rect(4, 4, WIDTH - 8, HEIGHT - 8, RULE_MUTED, 1)

    # =========================================================================
    # 1. MASTHEAD (y = 8 .. 96, ~96 px tall)
    # =========================================================================
    c.hline(margin_x, 9, content_w, INK, 2)
    c.hline(margin_x, 13, content_w, INK, 1)

    mast_title = "WORLD NEWS"
    mast_w = measure_text(mast_title, 6, gap_units=1)
    side_rule_w = (content_w - mast_w - 36) // 2
    if side_rule_w > 20:
        left_rx = margin_x
        right_rx = WIDTH - margin_x - side_rule_w
        for rx in (left_rx, right_rx):
            c.hline(rx, 35, side_rule_w, INK, 1)
            c.hline(rx, 40, side_rule_w, RED, 2)
            c.hline(rx, 45, side_rule_w, INK, 1)

    c.draw_text_box(
        mast_title,
        (margin_x, 20, content_w, 44),
        scale=6,
        color=INK,
        align="center",
        max_lines=1,
        label="masthead.title",
    )

    c.hline(margin_x, 69, content_w, RULE_MUTED, 1)

    c.draw_text_box(
        "SATURDAY 28 NOVEMBER 2026 - THE WORLD IN ONE PAGE",
        (margin_x, 75, content_w, 16),
        scale=2,
        color=INK,
        align="center",
        max_lines=1,
        label="masthead.subtitle",
    )

    c.hline(margin_x, 95, content_w, RED, 2)

    # =========================================================================
    # 2. ROW OF THREE HERO CARDS (y = 104 .. 258)
    # =========================================================================
    hero_y = 104
    hero_h = 154
    hero_gutter = 10
    card_w = (content_w - 2 * hero_gutter) // 3  # (1004 - 20) // 3 = 328 px

    heroes = [
        {
            "accent": RED,
            "kicker": "IRAN BLOCKADE / GULF OF OMAN",
            "h1": "IRAN BLOCKADE:",
            "h2": "US HALTS SHIP",
            "deck": (
                "US disabled a Palau-flagged ship in the Gulf of Oman "
                "for breaching Iran's port blockade; Iran vowed to resist."
            ),
            "tag": "US FORCES - IRANIAN NAVAL PORT BLOCKADE",
        },
        {
            "accent": BLUE,
            "kicker": "MACY'S 100TH PARADE / NEW YORK",
            "h1": "MACY'S 100TH",
            "h2": "PARADE STAGED",
            "deck": (
                "NYC held its first weather-delayed Thanksgiving Parade "
                "2 days after a nor'easter: 100 balloons, 1,000 clowns."
            ),
            "tag": "SATURDAY DO-OVER - TWO DAYS LATE IN NYC",
        },
        {
            "accent": RED,
            "kicker": "CALIFORNIA QUAKE / MANHATTAN BEACH",
            "h1": "CALIFORNIA 5.0",
            "h2": "QUAKE HITS LAX",
            "deck": (
                "A 2nd large shock & dozens of aftershocks followed; glass "
                "shattered at LAX and a Delta jet aborted its landing."
            ),
            "tag": "SOUTHERN CALIFORNIA - MAGNITUDE 5.0 QUAKE",
        },
    ]

    for idx, hero in enumerate(heroes):
        cx = margin_x + idx * (card_w + hero_gutter)
        c.fill_rect(cx, hero_y, card_w, hero_h, CARD_BG)
        c.stroke_rect(cx, hero_y, card_w, hero_h, INK, 1)

        # Colored top kicker banner
        c.fill_rect(cx, hero_y, card_w, 19, hero["accent"])
        c.draw_text_box(
            hero["kicker"],
            (cx + 6, hero_y + 6, card_w - 12, 9),
            scale=1,
            color=PAPER,
            align="left",
            max_lines=1,
            label=f"hero[{idx}].kicker",
        )

        # Two-line 3x headline
        c.draw_text_box(
            hero["h1"],
            (cx + 6, hero_y + 27, card_w - 12, 22),
            scale=3,
            color=INK,
            align="left",
            max_lines=1,
            label=f"hero[{idx}].h1",
        )
        c.draw_text_box(
            hero["h2"],
            (cx + 6, hero_y + 53, card_w - 12, 22),
            scale=3,
            color=INK,
            align="left",
            max_lines=1,
            label=f"hero[{idx}].h2",
        )

        c.hline(cx + 6, hero_y + 82, card_w - 12, RULE_MUTED, 1)

        # Two lines of 1x deck text
        c.draw_text_box(
            hero["deck"],
            (cx + 6, hero_y + 90, card_w - 12, 20),
            scale=1,
            color=INK,
            align="left",
            line_gap=5,
            max_lines=2,
            label=f"hero[{idx}].deck",
        )

        # Subtle bottom summary bar inside card
        c.fill_rect(cx + 1, hero_y + hero_h - 21, card_w - 2, 20, STRIP_BG)
        c.hline(cx + 1, hero_y + hero_h - 21, card_w - 2, RULE_MUTED, 1)
        c.draw_text_box(
            hero["tag"],
            (cx + 6, hero_y + hero_h - 14, card_w - 12, 9),
            scale=1,
            color=hero["accent"],
            align="left",
            max_lines=1,
            label=f"hero[{idx}].tag",
        )

        if idx < 2:
            vx = cx + card_w + hero_gutter // 2
            c.vline(vx, hero_y, hero_h, RULE_MUTED, 1)

    c.hline(margin_x, 266, content_w, INK, 2)
    c.hline(margin_x, 270, content_w, INK, 1)

    # =========================================================================
    # 3. TWO-COLUMN REGION SECTIONS (y = 278 .. 888)
    # =========================================================================
    col_gutter = 14
    col_w = (content_w - col_gutter) // 2  # (1004 - 14) // 2 = 495 px
    left_col_x = margin_x
    right_col_x = margin_x + col_w + col_gutter
    center_rule_x = margin_x + col_w + col_gutter // 2

    region_rows = [
        (
            {
                "title": "MIDDLE EAST",
                "accent": RED,
                "stories": [
                    (
                        RED,
                        "GAZA - MEDECINS SANS FRONTIERES CLINIC",
                        "Israeli Strike Kills 2 Unarmed MSF Guards",
                        "At Gaza City clinic, MSF demanded independent probe; Hamas chief's son survived strike.",
                    ),
                    (
                        BLUE,
                        "ISRAEL POLITICS - UNITY GOVERNMENT",
                        "Netanyahu Offers Eisenkot PM Rotation",
                        "PM Netanyahu offered rival Gadi Eisenkot a deal to serve first as PM in unity government.",
                    ),
                    (
                        RED,
                        "KUWAIT-IRAN - DRONE ATTACK ROW",
                        "Kuwait Summons Iran Envoy Over Drones",
                        "Kuwait summoned Iran's envoy after a drone attack killed 2 people.",
                    ),
                ],
            },
            {
                "title": "ASIA-PACIFIC",
                "accent": BLUE,
                "stories": [
                    (
                        BLUE,
                        "TAIWAN VOTE - LOCAL ELECTIONS",
                        "KMT Keeps Taipei as China Sends Jets",
                        "Opposition Kuomintang kept control of Taipei as China sent warplanes around the island.",
                    ),
                    (
                        RED,
                        "AUSTRALIA - VICTORIA STATE ELECTION",
                        "Coalition Ends 12 Years of Labor Rule",
                        "Liberal-National win sets Jess Wilson to become first woman elected premier of Victoria.",
                    ),
                    (
                        RED,
                        "AFGHANISTAN - KUNAR PROVINCE",
                        "Blast Near Kunar School Kills 7",
                        "An explosion near a school in Kunar province killed 7 people and injured 97.",
                    ),
                ],
            },
        ),
        (
            {
                "title": "EUROPE",
                "accent": BLUE,
                "stories": [
                    (
                        RED,
                        "ALBANIA - INDEPENDENCE DAY",
                        "Tirana Crowds Demand PM Rama Resign",
                        "Thousands demonstrated in Tirana demanding PM Edi Rama resign over alleged corruption.",
                    ),
                    (
                        RED,
                        "UK CYBER - DEPT. FOR WORK AND PENSIONS",
                        "Cyberattack Takes DWP Services Offline",
                        "Welfare and benefit services went offline in the attack, while payments continue normally.",
                    ),
                    (
                        BLUE,
                        "SPAIN VOTE - GENERAL ELECTION",
                        "Spain Holds Reflection Day Before Poll",
                        "Spain votes Sunday in a general election, after a Saturday reflection day.",
                    ),
                    (
                        BLUE,
                        "FRANCE RATINGS - DEFICIT TARGET",
                        "S&P Keeps France at A+ Negative Outlook",
                        "Standard & Poor's kept France at A+ (negative); Paris holds a 5% deficit target for 2027.",
                    ),
                ],
            },
            {
                "title": "AMERICAS",
                "accent": RED,
                "stories": [
                    (
                        RED,
                        "UKRAINE - HOLODOMOR & OVERNIGHT STRIKES",
                        "162 Drones Hit; Zelenskyy Denounces Trump",
                        "Drones hit Dnipro & cities; on Holodomor, Zelenskyy denounced Trump calling Putin a friend.",
                    ),
                    (
                        BLUE,
                        "INDIA-US - TRADE NEGOTIATIONS",
                        "India and US Near Bilateral Trade Deal",
                        "India and the United States are close to concluding a bilateral trade agreement.",
                    ),
                    (
                        RED,
                        "MEXICO-US - CROSS-BORDER SECURITY",
                        "Mexico and US Wage Joint Cartel Fight",
                        "Mexico and the United States advanced a joint fight against cartels.",
                    ),
                    (
                        BLUE,
                        "FALKLANDS - MARITIME TRIBUNAL",
                        "Tribunal Rejects Argentina Oil Bid, 18-3",
                        "International tribunal voted 18 to 3 against Argentina's bid to halt Falklands oil drilling.",
                    ),
                ],
            },
        ),
        (
            {
                "title": "TECH AND CYBER",
                "accent": RED,
                "stories": [
                    (
                        BLUE,
                        "OPENAI V APPLE - LEGAL COUNTERCLAIMS",
                        "OpenAI Files Counterclaims Against Apple",
                        "OpenAI alleged Apple pressured suppliers to shun its devices & misused confidential info.",
                    ),
                    (
                        RED,
                        "USAF CLOUD - DEFENSE COMPUTING",
                        "Hackers Breach US Air Force Cloud One",
                        "Hackers breached the US Air Force's flagship Cloud One computing platform.",
                    ),
                    (
                        RED,
                        "BREACHES - TODOIST & 1PASSWORD",
                        "Todoist 6% Hit; 1Password Vaults Safe",
                        "Todoist: 6% of users hit by exposed records; 1Password: data accessed, vaults unaffected.",
                    ),
                ],
            },
            {
                "title": "SCIENCE AND SPORT",
                "accent": BLUE,
                "stories": [
                    (
                        BLUE,
                        "SPACE - ASTEROID DIMORPHOS",
                        "Hera Finds Stadium Crater on Dimorphos",
                        "ESA's Hera saw a stadium-sized crater from NASA's DART hit, cutting its orbit by 33 min.",
                    ),
                    (
                        RED,
                        "SPORT - FORMULA ONE QATAR",
                        "Qatar Qualifying Tension Hits Mercedes",
                        "Formula One qualifying in Qatar brought tension involving Kimi Antonelli and Mercedes.",
                    ),
                    (
                        BLUE,
                        "SPORT - FOOTBALL & RUGBY RESULTS",
                        "Brentford Beat Man Utd; NZ Top England",
                        "Rugby: NZ beat England. Football: Rangers beat Falkirk late; 10-man Bayern drew at Hamburg.",
                    ),
                ],
            },
        ),
    ]

    cur_row_y = 278
    row_heights = [182, 232, 182]

    c.vline(center_rule_x, cur_row_y, sum(row_heights) + 16, INK, 1)

    for r_idx, ((left_sec, right_sec), row_h) in enumerate(zip(region_rows, row_heights)):
        for c_idx, (sec_x, sec) in enumerate(((left_col_x, left_sec), (right_col_x, right_sec))):
            # Section header ribbon
            c.fill_rect(sec_x, cur_row_y, 8, 22, sec["accent"])
            c.fill_rect(sec_x + 8, cur_row_y, col_w - 8, 22, STRIP_BG)
            c.hline(sec_x, cur_row_y + 22, col_w, INK, 1)
            c.draw_text_box(
                sec["title"],
                (sec_x + 15, cur_row_y + 4, col_w - 20, 15),
                scale=2,
                color=INK,
                align="left",
                max_lines=1,
                label=f"region[{r_idx},{c_idx}].title",
            )

            stories = sec["stories"]
            sy = cur_row_y + 30
            story_step = 48 if len(stories) == 4 else 50
            for s_idx, (k_color, kicker, subhead, deck) in enumerate(stories):
                c.draw_text_box(
                    kicker,
                    (sec_x + 2, sy, col_w - 4, 8),
                    scale=1,
                    color=k_color,
                    align="left",
                    max_lines=1,
                    label=f"region[{r_idx},{c_idx}].story[{s_idx}].kicker",
                )
                c.draw_text_box(
                    subhead,
                    (sec_x + 2, sy + 11, col_w - 4, 15),
                    scale=2,
                    color=INK,
                    align="left",
                    max_lines=1,
                    label=f"region[{r_idx},{c_idx}].story[{s_idx}].subhead",
                )
                c.draw_text_box(
                    deck,
                    (sec_x + 2, sy + 30, col_w - 4, 8),
                    scale=1,
                    color=INK,
                    align="left",
                    max_lines=1,
                    label=f"region[{r_idx},{c_idx}].story[{s_idx}].deck",
                )
                if s_idx + 1 < len(stories):
                    c.hline(sec_x + 2, sy + 43, col_w - 4, RULE_MUTED, 1)
                sy += story_step

        cur_row_y += row_h
        if r_idx < 2:
            c.hline(margin_x, cur_row_y + 2, content_w, INK, 1)
            cur_row_y += 8

    # =========================================================================
    # 4. NUMBERS STRIP NEAR THE BOTTOM (y = 896 .. 980)
    # =========================================================================
    strip_y = 896
    strip_h = 82
    c.fill_rect(margin_x, strip_y, content_w, strip_h, CARD_BG)
    c.stroke_rect(margin_x, strip_y, content_w, strip_h, INK, 1)
    c.fill_rect(margin_x, strip_y, content_w, 18, INK)
    c.draw_text_box(
        "BY THE NUMBERS  -  KEY FIGURES REPORTED SATURDAY 28 NOVEMBER 2026",
        (margin_x + 8, strip_y + 6, content_w - 16, 8),
        scale=1,
        color=PAPER,
        align="center",
        max_lines=1,
        label="numbers.header",
    )

    numbers = [
        (RED, "18-3", "Falklands oil vote", "Argentina bid fails"),
        (BLUE, "100", "Macy's Parade ed.", "staged in New York"),
        (RED, "33 MIN", "Dimorphos orbit cut", "after NASA DART hit"),
        (BLUE, "5.0", "California quake", "off Manhattan Beach"),
        (RED, "162", "Drones at Ukraine", "reported overnight"),
        (BLUE, "6%", "6 percent Todoist", "user accounts hit"),
    ]

    num_count = len(numbers)
    for n_idx, (n_col, big_num, cap1, cap2) in enumerate(numbers):
        nx0 = margin_x + (content_w * n_idx) // num_count
        nx1 = margin_x + (content_w * (n_idx + 1)) // num_count
        nw = nx1 - nx0
        c.draw_text_box(
            big_num,
            (nx0 + 6, strip_y + 25, nw - 12, 22),
            scale=3,
            color=n_col,
            align="center",
            max_lines=1,
            label=f"numbers[{n_idx}].value",
        )
        c.draw_text_box(
            cap1,
            (nx0 + 4, strip_y + 53, nw - 8, 8),
            scale=1,
            color=INK,
            align="center",
            max_lines=1,
            label=f"numbers[{n_idx}].cap1",
        )
        c.draw_text_box(
            cap2,
            (nx0 + 4, strip_y + 65, nw - 8, 8),
            scale=1,
            color=INK,
            align="center",
            max_lines=1,
            label=f"numbers[{n_idx}].cap2",
        )
        if n_idx + 1 < num_count:
            c.vline(nx1, strip_y + 18, strip_h - 18, RULE_MUTED, 1)

    # =========================================================================
    # 5. FOOTER (y = 986 .. 1018)
    # =========================================================================
    c.hline(margin_x, 985, content_w, RED, 2)
    c.draw_text_box(
        "Sources: AP, Reuters, ESA, MSF, ABC, ITLOS, USGS.",
        (margin_x, 992, content_w, 8),
        scale=1,
        color=INK,
        align="center",
        max_lines=1,
        label="footer.sources",
    )
    c.draw_text_box(
        "Illustrated summary. Figures as reported on 28 November 2026.",
        (margin_x, 1004, content_w, 8),
        scale=1,
        color=INK,
        align="center",
        max_lines=1,
        label="footer.disclaimer",
    )
    c.hline(margin_x, 1016, content_w, INK, 1)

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
