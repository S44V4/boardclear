"""Sample at 1 Hz. All timestamps in geometry files are clip-relative seconds."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from fetch_samples import ROOT, RAW, MANIFEST, approved, digest, verify

CACHE = ROOT / "data/cache"
EVIDENCE = ROOT / "evidence/screenshots"
MODEL = "human_segmentation_pphumanseg_2023mar.onnx"
WEIGHTS = "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/human_segmentation_pphumanseg/"
SHA = "552d8a984054e59b5d773d24b9b12022b22046ceb2bbc4c9aaeaceb36a9ddf24"


def network():
    CACHE.mkdir(exist_ok=True, parents=True)
    path = CACHE / MODEL
    if not path.exists():
        with urlopen(WEIGHTS + MODEL, timeout=60) as source:
            path.write_bytes(source.read())
    if digest(path) != SHA:
        raise ValueError("Segmentation weights failed SHA-256 verification")
    return cv.dnn.readNet(str(path))


def segment(net, frame):
    net.setInput(cv.dnn.blobFromImage(frame, 1 / 127.5, (192, 192), (127.5,) * 3, swapRB=True))
    scores = net.forward()[0].transpose(1, 2, 0)
    return cv.resize(scores, frame.shape[1::-1]).argmax(2).astype(np.uint8)


def frames(path, height=360):
    # Sample the first frame at each integer second, including second zero.
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf",
           f"fps=1:start_time=0:round=up,scale=640:{height}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        while chunk := proc.stdout.read(640 * height * 3):
            yield np.frombuffer(chunk, np.uint8).reshape(height, 640, 3)
        if proc.wait():
            raise ValueError("Decode failure")


def polygon(frame, corners):
    h, w = frame.shape[:2]
    if corners is None:
        # Crude fallback for a fixed camera. Inspect the outline before using it.
        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
        green = cv.inRange(hsv, (30, 30, 28), (105, 255, 215))
        white = cv.inRange(hsv, (0, 0, 150), (179, 65, 255))
        dark = cv.inRange(hsv, (0, 0, 18), (179, 65, 110))
        contours = []
        for mask in (green, white, dark):
            closed = cv.morphologyEx(mask, cv.MORPH_CLOSE, np.ones((21, 21), np.uint8))
            contours.extend(cv.findContours(closed, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)[0])
        if not contours or max(map(cv.contourArea, contours)) < .1 * h * w:
            raise ValueError("Supply board corners manually")
        x, y, a, b = cv.boundingRect(max(contours, key=cv.contourArea))
        return np.int32([[x, y], [x+a-1, y], [x+a-1, y+b-1], [x, y+b-1]])
    points = np.asarray(corners, float)
    if points.shape != (4, 2) or not np.all((points >= 0) & (points <= 1)):
        raise ValueError("Expected four normalized board corners")
    quad = np.rint(points * [w - 1, h - 1]).astype(np.int32)
    if not cv.isContourConvex(quad) or cv.contourArea(quad, oriented=True) <= 0:
        raise ValueError("Order corners TL, TR, BR, BL")
    return quad


def green_panel(frame):
    """Use the largest visible green panel in a panning shot, or abstain."""
    h, w = frame.shape[:2]
    green = cv.inRange(cv.cvtColor(frame, cv.COLOR_BGR2HSV), (33, 22, 45), (105, 255, 223))
    closed = cv.morphologyEx(green, cv.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    contours = cv.findContours(closed, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)[0]
    if not contours:
        return None
    contour = max(contours, key=cv.contourArea)
    x, y, a, b = cv.boundingRect(contour)
    if cv.contourArea(contour) < .12 * w * h or a < .25 * w or b < .5 * h:
        return None
    return np.int32([[x, y], [x+a-1, y], [x+a-1, y+b-1], [x, y+b-1]])


def coverage(person, board):
    size = np.count_nonzero(board)
    if not size:
        raise ValueError("Empty board")
    return float(100 * np.count_nonzero(person & board) / size)


def tiles(frame, mask, quad):
    H = cv.getPerspectiveTransform(quad.astype(np.float32),
                                   np.float32([[0, 0], [479, 0], [479, 239], [0, 239]]))
    def grid(image):
        view = cv.warpPerspective(image, H, (480, 240), flags=cv.INTER_NEAREST)
        return view.reshape(10, 24, 20, 24).mean((1, 3))
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    high = cv.absdiff(gray, cv.GaussianBlur(gray, (9, 9), 0))
    return grid(mask), grid((high > 20).astype(np.uint8))


def reveals(hidden, detail):
    """Look for persistent new edges across a covered interval in a fixed shot."""
    events = []
    for y, x in np.ndindex(hidden.shape[1:]):
        clear = hidden[:, y, x] < .05
        for first in np.flatnonzero(clear[1:] & ~clear[:-1]) + 1:
            if first + 1 >= len(clear) or not clear[first + 1]:
                continue
            start = first - 1
            while start and not clear[start - 1]:
                start -= 1
            if start < 2 or not clear[start - 2] or hidden[start:first, y, x].max() < .6:
                continue
            before = detail[start-2:start, y, x].max()
            if detail[first:first+2, y, x].min() - before >= .06:
                events.append((int(start), int(first), x, y))
    return events


def stamp(second):
    return f"{second // 60:02d}:{second % 60:02d}"


def label(image, r, change):
    footer = Image.new("RGB", (image.width, image.height + 56), "#101e30")
    footer.paste(image)
    draw = ImageDraw.Draw(footer)
    font = ImageFont.load_default(size=14)
    for i, text in enumerate([r["attribution"] + "  |  " + r["license"], r["url"] + "  |  " + change]):
        draw.text((14, image.height + 7 + i * 22), text, font=font, fill="white")
    return footer


def chart(r, values):
    seen = [v for v in values if v is not None]
    im = Image.new("RGB", (960, 358), "#f5f8fb")
    d = ImageDraw.Draw(im)
    ink = "#10243c"
    def text(x, y, s, size=15):
        d.text((x, y), s, fill=ink, font=ImageFont.load_default(size=size))
    text(28, 15, "Board area covered by the presenter", 25)
    text(28, 52, f"Lecture {r['id'][2:]}   /   mean {np.mean(seen):.1f}%   /   {sum(v > 20 for v in seen)} of {len(seen)} board samples above 20%   /   1 frame per second", 16)
    top = max(40, int(np.ceil(max(seen) / 10)) * 10)
    def y(v):
        return 301 - v * 205 / top
    for level in range(0, top + 1, 10):
        text(18, y(level) - 8, f"{level}%")
        d.line((65, y(level), 918, y(level)), "#b74424" if level == 20 else "#ced9e4", 2)
    for sec in range(0, 301, 60):
        text(45 + 853 * sec / 300, 315, stamp(r["start"] + sec))
    for i, v in enumerate(values):
        xx = 65 + 853 * i / 300
        if v is None:
            d.line((xx, 96, xx, 301), "#d5dce6", 3)
        elif i and values[i-1] is not None:
            d.line((xx-853/300, y(values[i-1]), xx, y(v)), "#006f74", 3)
        else:
            d.point((xx, y(v)), "#006f74")
    return label(im, r, "BoardClear analysis at source time. Grey gaps = no usable board.")


def example(frame, mask, quad):
    result = frame.copy()
    inside = mask.astype(bool)
    result[inside] = .60 * result[inside] + np.array([20, 56, 96])
    cv.polylines(result, [quad], True, (170, 255, 75), 2, cv.LINE_AA)
    return Image.fromarray(cv.cvtColor(result, cv.COLOR_BGR2RGB))


def measure(r, geometry, net):
    approved(r)
    name = r["id"]
    path = RAW / (name + ".mp4")
    verify(path, r["sha256"])
    values, blocked, edges = [], [], []
    best = None
    shots = geometry.get("shots", {"0": geometry.get("corners")})
    events = []
    start = 0
    moving = geometry.get('moving_green', False)
    for t, frame in enumerate(frames(path, geometry.get('height', 360))):
        person = segment(net, frame)
        if moving:
            quad = green_panel(frame)
            board = None if quad is None else cv.fillConvexPoly(
                np.zeros(frame.shape[:2], np.uint8), quad, 1)
        elif str(t) in shots or t == 0:
            if blocked:
                events.extend((a+start, b+start, x, y) for a, b, x, y in reveals(
                    np.array(blocked), np.array(edges)))
            blocked, edges, start = [], [], t
            points = shots.get(str(t))
            if points == "skip":
                board = None
            else:
                quad = polygon(frame, points)
                board = cv.fillConvexPoly(np.zeros(frame.shape[:2], np.uint8), quad, 1)
        if board is None:
            values.append(None)
            continue
        v = coverage(person, board)
        if best is None or v > best[0]:
            best = v, t, example(frame, person, quad)
        values.append(v)
        if moving:
            continue  # A tile no longer identifies the same writing across frames.
        a, b = tiles(frame, person, quad)
        blocked.append(a)
        edges.append(b)
    if len(values) != 300:
        raise ValueError(f"Expected 300 samples, got {len(values)}")
    if blocked:
        events.extend((a+start, b+start, x, y) for a, b, x, y in reveals(
            np.array(blocked), np.array(edges)))
    seen = [v for v in values if v is not None]
    if not seen:
        raise ValueError("No board frames")
    spans = [end - begin for begin, end, _, _ in events]
    manual = [mark["clear"] - mark["stroke"] for mark in geometry.get("marks", [])]
    summary = dict(id=name, frames=len(values), board_frames=len(seen), mean=round(float(np.mean(seen)), 3),
                   peak=round(best[0], 3), peak_second=best[1], above20=sum(v > 20 for v in seen),
                   percent_above20=round(100 * sum(v > 20 for v in seen) / len(seen), 3),
                   manual_delays_s=manual, candidates=len(events), median_blocked_s=float(np.median(spans)) if spans else None,
                   midpoint_delay_s=float(np.median(spans)) / 2 if spans else None)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    chart(r, values).save(EVIDENCE / f"{name}-coverage.png")
    label(best[2], r, f"{stamp(r['start'] + best[1])} mask overlay, {best[0]:.1f}%").save(
        EVIDENCE / f"{name}-example.png")
    table = ROOT / "evidence/measurements"
    table.mkdir(exist_ok=True)
    for suffix, headers, rows in [
        ("coverage", ["source_second", "covered_percent"], enumerate(values, r["start"])),
        ("reveals", ["blocked_from", "clear_at", "column", "row"], events)
    ]:
        if suffix == "reveals" and moving:
            continue
        with (table / f"{name}-{suffix}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["# " + " | ".join([r["attribution"], r["license"], r["url"], "BoardClear analysis"])])
            writer.writerow(headers)
            writer.writerows(rows)
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--corners", type=Path, default=Path(__file__).with_name("corners.json"), help="JSON keyed by clip ID")
    args = p.parse_args()
    geometry = json.loads(args.corners.read_text(encoding="utf-8")) if args.corners else {}
    cv.setNumThreads(1)
    net = network()
    for row in json.loads(MANIFEST.read_text(encoding="utf-8"))["approved"]:
        measure(row, geometry.get(row["id"], {}), net)
