"""Pure synthetic board and camera truth, in RGB and source milliseconds."""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

import cv2
import numpy as np
from numpy.typing import NDArray

Image = NDArray[np.uint8]
Mask = NDArray[np.bool_]
Surface = Literal["white", "green", "black"]
Kind = Literal["partial", "full"]

# Small 16:9 reference plane. Integer cadence gives exact millisecond timestamps.
WIDTH, HEIGHT = 256, 144
FPS, SECONDS = 5, 12
STEP_MS = 1000 // FPS
# Hold across an entire line of fresh writing, then reveal before the full wipe.
HOLD_START, RELEASE = 2000, 7000
PARTIAL_MS, FULL_MS = 5000, 9000
# Sensor displacement in pixels, intensity noise in 8-bit RGB levels.
SHAKE_PX, NOISE_SD = 1.25, 3.0
# Midpoint between dark marker and light surface, or chalk and dark surface.
INK_SPLIT = 150


@dataclass(frozen=True)
class Erase:
    time_ms: int
    kind: Kind


@dataclass(frozen=True)
class Scene:
    surface: Surface
    seed: int

    @property
    def erases(self) -> tuple[Erase, ...]:
        return (Erase(PARTIAL_MS, "partial"), Erase(FULL_MS, "full"))

    @property
    def slide_count(self) -> int:
        return len(self.erases) + 1  # the last nonblank board survives to EOF


@dataclass(frozen=True)
class Sample:
    time_ms: int
    clean: Image
    ink: Mask
    board_person: Mask
    recoverable: Mask
    camera: Image
    camera_person: Mask
    transform: NDArray[np.float64]


def strokes(surface: Surface, gray: Image) -> Mask:
    """Binarize canonical uint8 luminance using the known board polarity."""
    if gray.dtype != np.uint8 or gray.ndim != 2:
        raise ValueError("Expected an 8-bit luminance plane")
    return np.asarray(gray < INK_SPLIT if surface == "white" else gray > INK_SPLIT, dtype=bool)


def _write(ink: Image, t: int) -> None:
    # Schedule in ms, endpoints in board pixels. Only the annotation is erased at 5 s.
    paths = (
        (0, (15, 23), (82, 23)),
        (600, (16, 31), (78, 31)),
        (1200, (25, 86), (62, 48)),
        (1700, (62, 48), (92, 86)),
        (2600, (107, 62), (149, 62)),
        (3400, (128, 43), (128, 81)),
        (4200, (110, 97), (151, 97)),
        (5600, (23, 53), (80, 77)),
        (6400, (82, 77), (30, 106)),
        (7500, (173, 40), (223, 85)),
        (8200, (173, 85), (223, 40)),
        (9300, (33, 118), (33, 21)),
        (10000, (33, 118), (224, 118)),
        (10600, (44, 109), (109, 54)),
        (11300, (109, 54), (197, 36)),
    )
    if t == PARTIAL_MS:
        ink[40:115, :100] = 0
    if t == FULL_MS:
        ink.fill(0)
    # Half-second pen strokes, drawn progressively rather than popping into view.
    draw_ms = 500
    for start, a, b in paths:
        if start <= t < start + draw_ms + STEP_MS:
            fraction = min(1.0, (t - start + STEP_MS) / draw_ms)
            end = tuple(round(x + (y - x) * fraction) for x, y in zip(a, b, strict=True))
            cv2.line(ink, a, (end[0], end[1]), 1, 2)


def _person(t: int) -> Image:
    # Walk in, stand over the central writing, then walk off to the right.
    x = round(128 * t / HOLD_START) if t < HOLD_START else 128
    if t >= RELEASE:
        x += round((t - RELEASE) * 0.10)  # 100 pixels/s after the hold
    mask = np.zeros((HEIGHT, WIDTH), np.uint8)
    cv2.circle(mask, (x, 29), 15, 1, -1)
    cv2.ellipse(mask, (x, 91), (31, 55), 0, 0, 360, 1, -1)
    for sign in (-1, 1):
        cv2.line(mask, (x + sign * 16, 60), (x + sign * 41, 85), 1, 11)
        cv2.line(mask, (x + sign * 13, 112), (x + sign * 17, HEIGHT), 1, 17)
    return mask


def generate(scene: Scene) -> Iterator[Sample]:
    """Each yielded sample owns its data. No process-wide RNG or clock."""
    color = {"white": (238, 238, 232), "green": (31, 85, 62), "black": (30, 30, 34)}
    rng = np.random.default_rng(scene.seed)
    src = np.array(
        [[0, 0], [WIDTH - 1, 0], [WIDTH - 1, HEIGHT - 1], [0, HEIGHT - 1]], dtype=np.float32
    )
    # Inset trapezoid leaves a margin for whole-frame jitter.
    dst = np.array([[9, 5], [242, 13], [249, 138], [6, 133]], dtype=np.float32)
    ink = np.zeros((HEIGHT, WIDTH), np.uint8)
    seen = np.zeros_like(ink, dtype=bool)
    for t in range(0, SECONDS * 1000, STEP_MS):
        old = ink.copy()
        _write(ink, t)
        clean = np.full((HEIGHT, WIDTH, 3), color[scene.surface], dtype=np.uint8)
        clean[ink != 0] = (24, 28, 32) if scene.surface == "white" else (231, 234, 225)
        person = _person(t)
        seen[old != ink] = False
        if t == FULL_MS:
            seen.fill(False)
        seen |= person == 0
        shift = rng.uniform(-SHAKE_PX, SHAKE_PX, (1, 2)).astype(np.float32)
        transform = np.asarray(cv2.getPerspectiveTransform(src, dst + shift), dtype=np.float64)
        size = (WIDTH, HEIGHT)
        camera = cv2.warpPerspective(clean, transform, size)
        projected = cv2.warpPerspective(person, transform, size, flags=cv2.INTER_NEAREST)
        camera[projected != 0] = (175, 92, 77)
        noise = rng.normal(0, NOISE_SD, camera.shape)
        yield Sample(
            t,
            clean,
            ink.astype(bool),
            person.astype(bool),
            seen.copy(),
            np.clip(camera + noise, 0, 255).astype(np.uint8),
            projected.astype(bool),
            transform,
        )
