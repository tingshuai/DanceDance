# Windows motion JSON extractor

Extracts a motion clip on Windows and writes the same JSON schema used by DesktopDance on both platforms. The utility is separate from DesktopDance and does not bundle its pose model into the desktop app.

## Setup

Install Python 3.10–3.12, then in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Download Google's MediaPipe Pose Landmarker Lite model from the [official Pose Landmarker documentation](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python) into `D:\CodexData\CodexDownloads\pose_landmarker_lite.task`.

## Extract

```powershell
python extract_motion.py input.mp4 ..\..\motion\my-dance.json `
  --model D:\CodexData\CodexDownloads\pose_landmarker_lite.task `
  --sheet check.png --start 2.0 --to 14.0
```

The clip should contain one person, full body in frame, fixed camera and no cuts. `--start` and `--to` select seconds in the source video. The output uses 17 joints in normalized coordinates with the origin at bottom left. `--sheet` writes a contact sheet for checking detection.

MediaPipe's landmarks are mapped to DesktopDance's existing joint names; neck and root are derived from shoulder and hip midpoints. Orange basketball detection is included. Other props are not inferred by this tool.
