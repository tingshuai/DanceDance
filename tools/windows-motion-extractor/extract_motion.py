#!/usr/bin/env python3
"""Extract a DanceDesktop-compatible motion JSON from a local video."""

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
    return [float(p.x), float(1 - p.y), max(0.0, min(1.0, confidence))]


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
        num_poses=1,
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
                if result.pose_landmarks:
                    lm = result.pose_landmarks[0]
                    for name, source in JOINTS.items():
                        if source is not None:
                            js[name] = point(lm, source, width, height)
                    # Vision's neck/root points are absent from MediaPipe; derive their midpoints.
                    ls, rs = lm[11], lm[12]
                    lh, rh = lm[23], lm[24]
                    def midpoint(a, b):
                        return [float((a.x + b.x) / 2), float(1 - (a.y + b.y) / 2),
                                max(0.0, min(1.0, min(float(a.visibility), float(b.visibility))))]
                    js["neck"] = midpoint(ls, rs)
                    js["root"] = midpoint(lh, rh)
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
    cv2.imwrite(str(path), cv2.vconcat(rows))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--model", type=Path, required=True, help="Google MediaPipe pose_landmarker_lite.task model")
    p.add_argument("--sheet", type=Path, help="Optional skeleton preview PNG")
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--to", type=float)
    p.add_argument("--sample-fps", type=float, default=30.0)
    args = p.parse_args()
    if not args.video.is_file() or not args.model.is_file():
        p.error("视频文件和 --model 模型文件都必须存在")
    extract(args)


if __name__ == "__main__":
    main()
