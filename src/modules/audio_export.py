"""Audio-only export: trim/speed/mute without rendering video frames."""
from pathlib import Path
import tempfile

from . import editor, ffmpeg_util, storage, settings, tasks, runtime
from .pipeline import prepare_sources


def can_copy_audio(seg, info, out_format):
    """Only copy a complete, time-aligned stream. Cuts need sample-accurate rendering."""
    return (info.get("audio_codec") == {"mp3": "mp3", "m4a": "aac"}.get(out_format, "-")
            and seg.start == 0 and seg.end == info["duration"] and seg.speed == 1 and not seg.mute
            and info.get("audio_start") in ("0.000000", "0", 0)
            and abs(info.get("audio_duration", 0) - info["duration"]) < .05)


def _clip_args(path, seg, info):
    duration = seg.output_duration()
    if seg.mute or not info["has_audio"]:
        args = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        filters = "anull"
    else:
        args = ["-ss", str(seg.start), "-t", str(seg.duration()), "-i", path]
        filters = ",".join(["asetpts=PTS-STARTPTS"] + editor.atempo_chain(seg.speed))
    return args + ["-vn", "-map", "0:a:0", "-af", filters + f",aresample=44100,apad,atrim=duration={duration:.9f}",
                   "-t", str(duration), "-ac", "2", "-ar", "44100"]


def export_audio(sources, out_dir, out_name="", out_format="m4a", on_progress=None, *,
                 quality="192k", require_audio=False):
    if out_format not in settings.AUDIO_FORMATS:
        raise ValueError("音频支持 M4A、MP3、WAV")
    if quality not in settings.AUDIO_QUALITY:
        raise ValueError("请选择有效的音质")
    clips = [(p, s, info) for p, rows, info in prepare_sources(sources) for s in rows]
    if require_audio and not any(info["has_audio"] for _, _, info in clips):
        raise ValueError("视频没有音轨，请换一个带声音的视频")
    directory = Path(settings.writable_directory(out_dir))
    storage.require_space(directory)
    total = sum(s.output_duration() for _, s, _ in clips)
    output = storage.reserve_output(directory, out_name, out_format)
    def report(p, message):
        tasks.check()
        if on_progress:
            on_progress(p, message)
    try:
        if quality == "auto" and len(clips) == 1:
            path, seg, info = clips[0]
            if can_copy_audio(seg, info, out_format):
                try:
                    ffmpeg_util.run_ffmpeg(["-i", path, "-map", "0:a:0", "-vn", "-c:a", "copy", output],
                        total_duration=total, on_progress=report, extra_message="直接提取原音轨")
                except tasks.Cancelled:
                    raise
                except RuntimeError:
                    # Some containers cannot carry the source stream unchanged.
                    report(0, "无法直接提取，正在转码")
                else:
                    report(100, "原音轨提取完成")
                    return output
        bitrate = "192k" if quality == "auto" else quality
        codec = {"m4a": ["-c:a", "aac", "-b:a", bitrate, "-movflags", "+faststart"],
                 "mp3": ["-c:a", "libmp3lame", "-b:a", bitrate], "wav": ["-c:a", "pcm_s16le"]}[out_format]
        if len(clips) == 1:
            # Avoid a full-length intermediate WAV when there is nothing to join.
            ffmpeg_util.run_ffmpeg([*_clip_args(*clips[0]), *codec, output], total_duration=total,
                                   on_progress=report, extra_message="保存音频")
            report(100, "音频导出完成")
            return output
        root = runtime.session_cache() / "audio"
        root.mkdir(parents=True, exist_ok=True)
        storage.require_space(root)
        with tempfile.TemporaryDirectory(prefix="audio_", dir=root) as temp:
            work = Path(temp)
            lines, completed = ["ffconcat version 1.0"], 0.0
            for index, (path, seg, info) in enumerate(clips):
                tasks.check()
                duration = seg.output_duration()
                target = work / f"{index:04d}.wav"
                args = _clip_args(path, seg, info) + ["-c:a", "pcm_s16le", str(target)]
                base, span = completed / total * 80, duration / total * 80
                ffmpeg_util.run_ffmpeg(args, total_duration=duration,
                    on_progress=lambda p, m: report(base + span * p / 100, m),
                    extra_message=f"提取音频 {index + 1}/{len(clips)}")
                lines.append(f"file '{target.name}'")
                completed += duration
            manifest = work / "audio.ffconcat"
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            # Keep '#' in the cache path out of FFmpeg's relative URL resolution.
            ffmpeg_util.run_ffmpeg(["-f", "concat", "-i", manifest.name, "-vn", *codec, output], cwd=work,
                total_duration=total, on_progress=lambda p, m: report(80 + p * .2, m), extra_message="保存音频")
            report(100, "音频导出完成")
        return output
    except BaseException:
        Path(output).unlink(missing_ok=True)
        raise
