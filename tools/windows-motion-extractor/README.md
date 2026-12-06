# Windows motion JSON extractor

Extracts a motion clip on Windows and writes the same JSON schema used by DanceDesktop on both platforms. The utility is separate from DanceDesktop and does not bundle its pose model into the desktop app.

## Setup

Install Python 3.10–3.12. Keep the virtual environment, pip cache and model under the downloads directory, then run in PowerShell:

```powershell
$extractEnv = 'D:\CodexData\CodexDownloads\DanceDanceMotionExtractor'
$repo = 'D:\work\workspace\DanceDance' # change this if the repository is elsewhere
New-Item -ItemType Directory -Force $extractEnv | Out-Null
New-Item -ItemType Directory -Force "$extractEnv\temp" | Out-Null
$env:TEMP = "$extractEnv\temp"
$env:TMP = $env:TEMP
py -m venv "$extractEnv\.venv"
$env:PIP_CACHE_DIR = "$extractEnv\pip-cache"
& "$extractEnv\.venv\Scripts\python.exe" -m pip install -r "$repo\tools\windows-motion-extractor\requirements.txt"
```

Download Google's MediaPipe Pose Landmarker Lite model from [Google's model storage](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task):

```powershell
Invoke-WebRequest 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task' `
  -OutFile "$extractEnv\pose_landmarker_lite.task"
```

## Extract

```powershell
& "$extractEnv\.venv\Scripts\python.exe" "$repo\tools\windows-motion-extractor\extract_motion.py" `
  'D:\Videos\input.mp4' 'D:\Videos\my-dance.json' `
  --model "$extractEnv\pose_landmarker_lite.task" `
  --sheet D:\Videos\check.png --start 2.0 --to 14.0
```

The clip should contain one person, full body in frame, fixed camera and no cuts. `--start` and `--to` select seconds in the source video. The output uses 17 joints in normalized coordinates with the origin at bottom left. `--sheet` writes a contact sheet for checking detection.

MediaPipe's landmarks are mapped to DanceDesktop's joint names; neck and root are derived from shoulder and hip midpoints. Orange basketball detection is included. Other props are not inferred by this tool.

The video and generated JSON remain on the local computer. After checking the preview image, import the JSON from the DanceDesktop control panel's **Add motion** button.
