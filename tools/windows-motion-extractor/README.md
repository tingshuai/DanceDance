# Windows motion JSON extractor

Extracts a motion clip on Windows and writes the same JSON schema used by DanceIcon on both platforms. The utility is separate from DanceIcon and does not bundle its pose model into the desktop app.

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

The clip should contain a clearly visible full body, use a fixed camera, and contain no cuts. `--start` and `--to` select seconds in the source video. The output uses 17 joints in normalized coordinates with the origin at bottom left. New files also include MediaPipe's estimated camera depth as an optional fourth joint value; DanceIcon uses it for subtle perspective scaling, while older DanceIcon builds ignore it. `--sheet` writes a contact sheet for checking detection.

### Select one person from a group

For a video with several people, add `--select-person`. On the first frame where MediaPipe finds people, a window shows their detected skeletons; click the intended person (for example, the center-stage lead). The extractor then writes only that person's joints to the DanceIcon JSON. It compares torso position, body scale, pose shape and recent movement between sampled frames. `--max-poses` sets how many people MediaPipe may detect (default `8`).

```powershell
& "$extractEnv\.venv\Scripts\python.exe" "$repo\tools\windows-motion-extractor\extract_motion.py" `
  'D:\Videos\group-dance.mp4' 'D:\Videos\lead-dance.json' `
  --model "$extractEnv\pose_landmarker_lite.task" `
  --sheet 'D:\Videos\lead-preview.png' --start 0 --to 12 `
  --select-person --max-poses 8
```

This is a lightweight pose-based tracker, not a person-identity/re-identification model. It can follow a clearly visible person through ordinary movement and short gaps, but may switch or lose the target when people cross, look similar, leave the frame, or fully occlude one another. A lost frame is left without joints instead of deliberately filling it with another person's pose. Review the preview sheet; for a difficult crossing, split the video into shorter clips and select the lead again in each clip, or crop the footage so other people are outside the frame. The GPU-free local workflow cannot reconstruct limbs hidden by other people.

MediaPipe's landmarks are mapped to DanceIcon's joint names; neck and root are derived from shoulder and hip midpoints. Depth is an estimate from a single camera view, so it can be less reliable during occlusion or fast turns. Orange basketball detection is included. Other props are not inferred by this tool.

The video and generated JSON remain on the local computer. After checking the preview image, import the JSON from the DanceIcon control panel's **Add motion** button.
