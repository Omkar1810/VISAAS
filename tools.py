from moviepy import VideoFileClip, TextClip, CompositeVideoClip
from langchain.tools import tool
import os
counter = 1
@tool
def get_video_info(file_path: str):
    """Returns the duration and size of a video file."""
    try:
        clip = VideoFileClip(file_path)
        return f"Duration: {clip.duration} seconds, Size: {clip.size}"
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def cut_video(video_path: str, start_time: str, end_time: str) -> str:

    """
    Cuts a video file from start_time to end_time and saves it as video_path_edit_counter.
    """
    try:
        # 1. Clean up inputs (the AI sometimes adds extra quotes)
        video_path = video_path.strip("'").strip('"')

        output_filename = video_path + "_edit_" + str(counter)
        
        # 2. Convert string times to floats (e.g., "10" -> 10.0)
        start = float(start_time)
        end = float(end_time)

        # 3. Perform the actual cut
        with VideoFileClip(video_path) as video:
            new_video = video.subclipped(start, end)
            new_video.write_videofile(output_filename, codec="libx264", audio_codec="aac")
        
        return f"Successfully cut video and saved as {output_filename} in {os.getcwd()}"
    
    except Exception as e:
        return f"Failed to cut video: {str(e)}"