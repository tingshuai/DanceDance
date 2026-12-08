#!/usr/bin/env python3
"""Extract a DanceIcon-compatible motion JSON from a local video."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


JOINTS = {
    "nose": 0,
    "neck": None,
    "lsho": 11,
    "rsho": 12,
    "lelb": 13,
    "relb": 14,
    "lwri": 15,
    "rwri": 16,
    "root": None,
    "lhip": 23,
    "rhip": 24,
    "lkne": 25,
    "rkne": 26,
    "lank": 27,
    "rank": 28,
    "lear": 7,
    "rear": 8,
}


def ball_in_frame(frame, width, height):
    """Find the largest basketball-orange component; same basic rule as the Mac extractor."""
    import cv2
    import numpy as np

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([4, 90, 70]), np.array([28, 255, 255]))
    count, labels, stats, centers = cv2.connectedComponentsWithStats(mask, 8)
    best = None
    best_score = 0.0
    for i in range(1, count):
        x, y, w, h, area = stats[i]
        if area < 10:
            continue
        radius = max(w, h) / 2
        if radius < 3 or radius > min(width, height) * 0.12:
            continue
        fill = area / (w * h)
        roundness = min(w, h) / max(w, h)
        conf = max(0, min(1, (fill - 0.4) / 0.3)) * max(0, min(1, (roundness - 0.45) / 0.3))
        score = area * conf
        if score > best_score:
            best_score = score
            cx, cy = centers[i]
            best = [float(cx / width), float(1 - cy / height), float(radius / height), float(conf)]
    return best


def point(landmarks, index, width, height):
    p = landmarks[index]
    confidence = min(float(getattr(p, "visibility", 1.0)), float(getattr(p, "presence", 1.0)))
    # MediaPipe's normalized landmark z is negative toward the camera. Keep it
    # as an optional fourth value; older DanceIcon builds ignore extra values.
    depth = float(getattr(p, "z", 0.0))
    return [float(p.x), float(1 - p.y), max(0.0, min(1.0, confidence)), depth]


POSE_BONES = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23),
              (12, 24), (23, 24), (23, 25), (25, 27), (24, 26), (26, 28)]
TRACK_JOINTS = (0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28)


def pose_to_candidate(landmarks):
    """Convert one MediaPipe pose to project joints plus a compact tracking signature."""
    js = {}
    for name, source in JOINTS.items():
        if source is not None:
            js[name] = point(landmarks, source, 1, 1)

    def midpoint(a, b):
        return [float((a.x + b.x) / 2), float(1 - (a.y + b.y) / 2),
                max(0.0, min(1.0, min(float(a.visibility), float(b.visibility)))),
                float((a.z + b.z) / 2)]

    js["neck"] = midpoint(landmarks[11], landmarks[12])
    js["root"] = midpoint(landmarks[23], landmarks[24])
    visible = [landmarks[i] for i in TRACK_JOINTS if float(getattr(landmarks[i], "visibility", 1.0)) >= 0.2]
    if len(visible) < 4:
        return {"j": js, "center": (js["root"][0], js["root"][1]), "scale": 0.1, "shape": {}}
    xs = [float(p.x) for p in visible]
    ys = [float(p.y) for p in visible]
    center = (js["root"][0], js["root"][1])
    scale = max(max(ys) - min(ys), 0.05)
    shape = {
        i: ((float(landmarks[i].x) - center[0]) / scale,
            (1 - float(landmarks[i].y) - center[1]) / scale)
        for i in TRACK_JOINTS
        if float(getattr(landmarks[i], "visibility", 1.0)) >= 0.35
    }
    return {"j": js, "center": center, "scale": scale, "shape": shape}


def draw_pose(cv2, image, landmarks, label, color):
    h, w = image.shape[:2]
    for a, b in POSE_BONES:
        pa, pb = landmarks[a], landmarks[b]
        if min(float(getattr(pa, "visibility", 1.0)), float(getattr(pb, "visibility", 1.0))) >= 0.2:
            cv2.line(image, (int(pa.x * w), int(pa.y * h)),
                     (int(pb.x * w), int(pb.y * h)), color, 2)
    xs = [float(landmarks[i].x) for i in TRACK_JOINTS
          if float(getattr(landmarks[i], "visibility", 1.0)) >= 0.2]
    ys = [float(landmarks[i].y) for i in TRACK_JOINTS
          if float(getattr(landmarks[i], "visibility", 1.0)) >= 0.2]
    if xs and ys:
        cv2.putText(image, label, (int(min(xs) * w), max(22, int(min(ys) * h) - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)


def choose_person(cv2, bgr, poses, candidates):
    """Pause on the first detected frame and let the user click the intended actor."""
    window = "Click the main person / 点击主角（Esc 取消）"
    preview = bgr.copy()
    h, w = preview.shape[:2]
    max_w, max_h = 1000, 600
    factor = min(1.0, max_w / w, max_h / h)
    view = cv2.resize(preview, (int(w * factor), int(h * factor)))
    for i, pose in enumerate(poses, 1):
        draw_pose(cv2, view, pose, str(i), (0, 255, 255))
    cv2.putText(view, "Click the main person / 点击主角", (14, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    selected = {"index": None}

    def on_mouse(event, x, y, flags, userdata):
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        px, py = x / factor, y / factor
        distances = [math.hypot(candidate["center"][0] * w - px,
                                (1 - candidate["center"][1]) * h - py)
                     for candidate in candidates]
        nearest = min(range(len(distances)), key=distances.__getitem__)
        if distances[nearest] <= max(70, candidates[nearest]["scale"] * h * 0.7):
            selected["index"] = nearest

    # Autosize keeps mouse callback coordinates aligned with the displayed image.
    # WINDOW_NORMAL starts at a small default size and silently scales the frame,
    # which makes the click-to-source coordinate conversion incorrect.
    cv2.namedWindow(window, cv2.WINDOW_AUTOSIZE)
    cv2.setMouseCallback(window, on_mouse)
    while selected["index"] is None:
        cv2.imshow(window, view)
        key = cv2.waitKey(30) & 0xFF
        if key == 27 or key == ord("q"):
            cv2.destroyWindow(window)
            raise SystemExit("已取消主角选择")
    cv2.destroyWindow(window)
    return selected["index"]


class PoseTracker:
    """Keep one selected pose through moderate movement and short occlusions."""
    def __init__(self, candidate, timestamp):
        self.last = candidate
        self.previous = None
        self.last_time = timestamp

    def _predicted_center(self, timestamp):
        x, y = self.last["center"]
        if self.previous is None:
            return x, y
        old_time, old_center = self.previous
        dt = self.last_time - old_time
        if dt <= 0:
            return x, y
        horizon = min(timestamp - self.last_time, 0.75)
        vx = max(-0.9, min(0.9, (x - old_center[0]) / dt))
        vy = max(-0.9, min(0.9, (y - old_center[1]) / dt))
        return x + vx * horizon, y + vy * horizon

    def match(self, candidates, timestamp):
        if not candidates:
            return None
        predicted = self._predicted_center(timestamp)
        lost = max(0.0, timestamp - self.last_time)
        gate = min(0.42, 0.14 + 0.28 * lost)
        scored = []
        for candidate in candidates:
            distance = math.hypot(candidate["center"][0] - predicted[0],
                                  candidate["center"][1] - predicted[1])
            if distance > gate:
                continue
            scale_cost = min(1.0, abs(math.log(max(candidate["scale"], 0.02) /
                                                max(self.last["scale"], 0.02))))
            shared = self.last["shape"].keys() & candidate["shape"].keys()
            if shared:
                pose_cost = min(1.0, sum(math.hypot(
                    self.last["shape"][i][0] - candidate["shape"][i][0],
                    self.last["shape"][i][1] - candidate["shape"][i][1]) for i in shared) / len(shared) / 1.5)
            else:
                pose_cost = 0.5
            score = 0.65 * distance / gate + 0.2 * scale_cost + 0.15 * pose_cost
            scored.append((score, candidate))
        if not scored:
            return None
        candidate = min(scored, key=lambda item: item[0])[1]
        self.previous = (self.last_time, self.last["center"])
        self.last = candidate
        self.last_time = timestamp
        return candidate


def extract(args):
    try:
        import cv2
        import mediapipe as mp
        import numpy as np
    except ImportError as exc:
        raise SystemExit(f"缺少依赖：{exc.name}。请按 README 安装 requirements.txt")

    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        raise SystemExit(f"无法打开视频：{args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not math.isfinite(fps) or fps <= 0:
        fps = 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
    end = min(args.to if args.to is not None else duration, duration)
    start = max(args.start, 0.0)
    if end - start < 0.3:
        raise SystemExit("提取区间太短或起止时间无效")

    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(args.model)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_poses=args.max_poses if args.select_person else 1,
        min_pose_detection_confidence=0.35,
        min_pose_presence_confidence=0.35,
        min_tracking_confidence=0.35,
    )
    frame_step = max(1, int(round(fps / min(args.sample_fps, fps))))
    step = frame_step / fps
    first_frame = max(0, int(math.ceil(start * fps)))
    actual_start = first_frame / fps
    cap.set(cv2.CAP_PROP_POS_FRAMES, first_frame)
    frames = []
    preview_frames = []
    preview_every = max(1, int(max(1, (end - start) / step) / 28))
    tracker = None
    selected_id = None
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
        index = 0
        frame_index = first_frame
        while frame_index / fps < end:
            ok, bgr = cap.read()
            if not ok:
                break
            if (frame_index - first_frame) % frame_step == 0:
                t = frame_index / fps
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = landmarker.detect_for_video(image, int((t - actual_start) * 1000))
                js = {}
                detected = result.pose_landmarks or []
                if args.select_person:
                    candidates = [pose_to_candidate(pose) for pose in detected]
                    if tracker is None and candidates:
                        selected_id = choose_person(cv2, bgr, detected, candidates)
                        tracker = PoseTracker(candidates[selected_id], t - actual_start)
                        js = candidates[selected_id]["j"]
                    elif tracker is not None:
                        matched = tracker.match(candidates, t - actual_start)
                        if matched is not None:
                            js = matched["j"]
                elif detected:
                    js = pose_to_candidate(detected[0])["j"]
                # The detector only needs a small image; coordinates are normalized to the source frame.
                small_h = 360
                small_w = max(2, int(small_h * width / height))
                small = cv2.resize(bgr, (small_w, small_h), interpolation=cv2.INTER_AREA)
                ball = ball_in_frame(small, small_w, small_h)
                elapsed = t - actual_start
                frames.append({"t": round(elapsed, 6), "j": js, "ball": ball})
                if args.sheet and index % preview_every == 0:
                    preview_w = 320
                    preview_h = max(1, int(height * preview_w / width))
                    preview_frames.append((cv2.resize(bgr, (preview_w, preview_h), interpolation=cv2.INTER_AREA), js, ball, elapsed))
                index += 1
                if index % 30 == 0:
                    print(f"已处理 {elapsed:.1f}s / {end - start:.1f}s", flush=True)
            frame_index += 1

    cap.release()
    if len(frames) < 8:
        raise SystemExit("有效帧不足 8 帧；请检查视频和时间区间")
    found = sum(1 for f in frames if len(f["j"]) >= 15)
    balls = sum(1 for f in frames if f["ball"] is not None)
    if found < 8:
        raise SystemExit(f"完整身体识别只有 {found} 帧，至少需要 8 帧；请检查机位、光线和人物是否全身入镜")
    data = {"fps": 1 / step, "aspect": width / height, "cuts": [], "frames": frames}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    if args.sheet:
        draw_sheet(cv2, preview_frames, args.sheet)
    print(f"帧数 {len(frames)}；人体识别 {found} 帧；识别到篮球 {balls} 帧；动作 JSON：{args.output}")


def draw_sheet(cv2, samples, path):
    import numpy as np

    if not samples:
        return
    tiles = []
    bones = [("neck", "root"), ("neck", "lsho"), ("neck", "rsho"), ("lsho", "lelb"),
             ("lelb", "lwri"), ("rsho", "relb"), ("relb", "rwri"), ("root", "lhip"),
             ("lhip", "lkne"), ("lkne", "lank"), ("root", "rhip"), ("rhip", "rkne"),
             ("rkne", "rank")]
    for image, joints, ball, stamp in samples[:28]:
        h, w = image.shape[:2]
        for a, b in bones:
            if a in joints and b in joints:
                pa, pb = joints[a], joints[b]
                cv2.line(image, (int(pa[0]*w), int((1-pa[1])*h)), (int(pb[0]*w), int((1-pb[1])*h)), (0,255,100), 2)
        for p in joints.values():
            cv2.circle(image, (int(p[0]*w), int((1-p[1])*h)), 3, (0,80,255), -1)
        if ball:
            cv2.circle(image, (int(ball[0]*w), int((1-ball[1])*h)), max(3, int(ball[2]*h)), (255,100,0), 2)
        cv2.putText(image, f"{stamp:.2f}s", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, .8, (255,255,255), 2)
        tile = cv2.resize(image, (320, int(h * 320 / w)))
        tiles.append(tile)
    cols = 4
    rows = [cv2.hconcat(tiles[i:i+cols]) for i in range(0, len(tiles), cols)]
    max_w = max(row.shape[1] for row in rows)
    rows = [cv2.copyMakeBorder(row, 0, 0, 0, max_w-row.shape[1], cv2.BORDER_CONSTANT) for row in rows]
    suffix = Path(path).suffix or ".png"
    encoded_ok, encoded = cv2.imencode(suffix, cv2.vconcat(rows))
    if not encoded_ok:
        raise RuntimeError(f"无法编码骨架预览图：{path}")
    Path(path).write_bytes(encoded.tobytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--model", type=Path, required=True, help="Google MediaPipe pose_landmarker_lite.task model")
    p.add_argument("--sheet", type=Path, help="Optional skeleton preview PNG")
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--to", type=float)
    p.add_argument("--sample-fps", type=float, default=30.0)
    p.add_argument("--select-person", action="store_true",
                   help="Detect several people, click the intended actor in the first detected frame, and track that pose")
    p.add_argument("--max-poses", type=int, default=8,
                   help="Maximum poses to detect with --select-person (default: 8)")
    args = p.parse_args()
    if args.max_poses < 2:
        p.error("--max-poses 至少为 2")
    if not args.video.is_file() or not args.model.is_file():
        p.error("视频文件和 --model 模型文件都必须存在")
    extract(args)


if __name__ == "__main__":
    main()
