using System;
using NAudio.Wave;

namespace DesktopDance
{
    /// <summary>Looping local soundtrack with beat analysis on the same samples sent to the output.</summary>
    public sealed class MotionAudioPlayer : IDisposable
    {
        WaveStream? reader;
        ISampleProvider? samples;
        WaveOutEvent? output;
        public bool IsPlaying => output?.PlaybackState == PlaybackState.Playing;
        public bool Muted { get => output?.Volume == 0; set { if (output != null) output.Volume = value ? 0 : 1; } }

        public void Start(string path, BeatAnalyzer analyzer, bool muted)
        {
            Stop();
            reader = MotionLibrary.IsVideo(path) ? new MediaFoundationReader(path) : new AudioFileReader(path);
            samples = reader is ISampleProvider sampleProvider ? sampleProvider : reader.ToSampleProvider();
            output = new WaveOutEvent { Volume = muted ? 0 : 1 };
            output.Init(new AnalysisLoopProvider(reader, samples, analyzer));
            output.Play();
        }
        public void Pause() { if (output?.PlaybackState == PlaybackState.Playing) output.Pause(); }
        public void Resume() { if (output?.PlaybackState == PlaybackState.Paused) output.Play(); }
        public void Stop()
        {
            try { output?.Stop(); } catch { }
            output?.Dispose(); output = null;
            reader?.Dispose(); reader = null;
            samples = null;
        }
        public void Dispose() => Stop();

        sealed class AnalysisLoopProvider : ISampleProvider
        {
            readonly WaveStream stream;
            readonly ISampleProvider source;
            readonly BeatAnalyzer analyzer;
            public WaveFormat WaveFormat => source.WaveFormat;
            public AnalysisLoopProvider(WaveStream stream, ISampleProvider source, BeatAnalyzer analyzer)
            {
                this.stream = stream;
                this.source = source;
                this.analyzer = analyzer;
            }
            public int Read(float[] buffer, int offset, int count)
            {
                int read = source.Read(buffer, offset, count);
                if (read == 0) { stream.Position = 0; read = source.Read(buffer, offset, count); }
                if (read > 0)
                {
                    int channels = Math.Max(1, WaveFormat.Channels);
                    int frames = read / channels;
                    var mono = new float[frames];
                    for (int i = 0; i < frames; i++)
                    {
                        float sum = 0;
                        for (int c = 0; c < channels; c++) sum += buffer[offset + i * channels + c];
                        mono[i] = sum / channels;
                    }
                    analyzer.Process(mono, frames, WaveFormat.SampleRate, Clock.Now - frames / (double)WaveFormat.SampleRate);
                }
                return read;
            }
        }
    }
}
