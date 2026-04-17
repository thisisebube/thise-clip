import os
from moviepy.video.io.VideoFileClip import VideoFileClip


def cut_clips(video_path: str, clips: list[dict], output_dir: str = "clips") -> list[str]:
    """
    Cut video into clips based on timestamps from Gemini analysis.
    Returns list of output file paths.
    """
    os.makedirs(output_dir, exist_ok=True)
    output_paths = []

    with VideoFileClip(video_path) as video:
        video_duration = video.duration

        for i, clip in enumerate(clips):
            start = float(clip["start"])
            end = float(clip["end"])

            # Clamp to video duration
            end = min(end, video_duration)

            if start >= video_duration or start >= end:
                print(f"Skipping clip {i+1}: invalid timestamps ({start}s - {end}s)")
                continue

            # Sanitize title for filename
            safe_title = "".join(c if c.isalnum() or c in " _-" else "" for c in clip.get("title", f"clip_{i+1}"))
            safe_title = safe_title.strip().replace(" ", "_")[:50]
            filename = f"clip_{i+1}_{safe_title}.mp4"
            output_path = os.path.join(output_dir, filename)

            subclip = video.subclipped(start, end)
            subclip.write_videofile(
                output_path,
                codec="libx264",
                audio_codec="aac",
                logger=None
            )
            output_paths.append(output_path)
            print(f"Saved: {output_path}")

    return output_paths
