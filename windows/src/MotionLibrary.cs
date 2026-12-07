using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;

namespace DesktopDance
{
    public static class MotionLibrary
    {
        public const string BuiltinId = "basketball-motion";
        static readonly string[] AudioExtensions = { ".mp3", ".wav" };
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

        public static string? ClipPath(string id)
        {
            string p = Path.Combine(AppPaths.MotionsDir, id + ".json");
            return File.Exists(p) ? p : id == BuiltinId ? null : null;
        }

        public static string? AudioPath(string id) => AudioExtensions.Select(ext => Path.Combine(AppPaths.MotionsDir, id + ext)).FirstOrDefault(File.Exists);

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
            string destination = Path.Combine(AppPaths.MotionsDir, id + extension);
            if (string.Equals(Path.GetFullPath(source), Path.GetFullPath(destination), StringComparison.OrdinalIgnoreCase)) return;
            foreach (string ext in AudioExtensions) try { File.Delete(Path.Combine(AppPaths.MotionsDir, id + ext)); } catch { }
            if (!AudioExtensions.Contains(extension)) throw new InvalidDataException("支持 MP3、WAV 音频");
            File.Copy(source, destination, true);
        }
    }
}
