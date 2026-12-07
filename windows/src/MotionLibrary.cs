using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;

namespace DesktopDance
{
    public static class MotionLibrary
    {
        public const string BuiltinId = "坤门第一式";
        const string RenamedLegacyId = "坤门2";
        const string RenamedId = "坤门第二式";
        static readonly string[] AudioExtensions = { ".mp3", ".wav" };
        static readonly string[] VideoExtensions = { ".mp4", ".m4v", ".mov", ".wmv", ".avi", ".mkv" };
        static readonly string[] MediaExtensions = AudioExtensions.Concat(VideoExtensions).ToArray();
        public static IReadOnlyList<string> Ids
        {
            get
            {
                try
                {
                    return new[] { BuiltinId }.Concat(
                        Directory.EnumerateFiles(AppPaths.MotionsDir, "*.json").Select(Path.GetFileNameWithoutExtension)
                            .OfType<string>().Where(s => !string.IsNullOrWhiteSpace(s)))
                        .Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
                }
                catch { return new[] { BuiltinId }; }
            }
        }

        public static string DisplayName(string id)
        {
            bool hasLegacy = Ids.Contains(RenamedLegacyId, StringComparer.OrdinalIgnoreCase);
            if (id == RenamedLegacyId) return RenamedId;
            if (id == RenamedId && hasLegacy) return RenamedId + "（另一份）";
            return id;
        }

        public static string? ClipPath(string id)
        {
            string p = Path.Combine(AppPaths.MotionsDir, id + ".json");
            return File.Exists(p) ? p : null;
        }

        public static string? AudioPath(string id)
        {
            string? imported = MediaExtensions.Select(ext => Path.Combine(AppPaths.MotionsDir, id + ext)).FirstOrDefault(File.Exists);
            if (imported != null) return imported;
            return id == BuiltinId ? BundledAudioPath() : null;
        }

        public static string? BundledAudioPath()
        {
            string dir = Path.Combine(AppPaths.Dir, "BuiltIn");
            string path = Path.Combine(dir, BuiltinId + ".mp3");
            try
            {
                if (File.Exists(path)) return path;
                using Stream? resource = Assembly.GetExecutingAssembly().GetManifestResourceStream(BuiltinId + ".mp3");
                if (resource == null) return null;
                Directory.CreateDirectory(dir);
                string temp = path + ".tmp";
                using (var output = new FileStream(temp, FileMode.Create, FileAccess.Write, FileShare.None)) resource.CopyTo(output);
                File.Move(temp, path, true);
                return path;
            }
            catch (Exception ex)
            {
                Log.Write("解压内置配乐失败：" + ex.Message);
                return null;
            }
        }

        public static bool IsVideo(string path) => VideoExtensions.Contains(Path.GetExtension(path), StringComparer.OrdinalIgnoreCase);

        public static string ImportClip(string source)
        {
            // Keep the action's visible name tied to the source filename. The ID is
            // also the basename used to pair its audio file.
            string baseId = Path.GetFileNameWithoutExtension(source);
            if (string.IsNullOrWhiteSpace(baseId)) baseId = "motion-" + Guid.NewGuid().ToString("N").Substring(0, 8);
            string id = baseId;
            int suffix = 2;
            while (string.Equals(id, BuiltinId, StringComparison.OrdinalIgnoreCase) || File.Exists(Path.Combine(AppPaths.MotionsDir, id + ".json")))
                id = baseId + "-" + suffix++;
            string path = Path.Combine(AppPaths.MotionsDir, id + ".json");
            File.Copy(source, path, false);
            return id;
        }

        public static void ImportAudio(string source, string id)
        {
            string extension = Path.GetExtension(source).ToLowerInvariant();
            if (!MediaExtensions.Contains(extension)) throw new InvalidDataException("支持 MP3、WAV 音频，以及 MP4、M4V、MOV、WMV、AVI、MKV 视频");
            string destination = Path.Combine(AppPaths.MotionsDir, id + extension);
            if (string.Equals(Path.GetFullPath(source), Path.GetFullPath(destination), StringComparison.OrdinalIgnoreCase)) return;
            foreach (string ext in MediaExtensions) try { File.Delete(Path.Combine(AppPaths.MotionsDir, id + ext)); } catch { }
            File.Copy(source, destination, true);
        }
    }
}
