import subprocess
subprocess.run(["ffmpeg","-y","-loop","1","-i","storyboard.webp","-i","suara.mp3","-t","20","-vf","scale=720:1280,zoompan=z='min(zoom+0.001,1.2)':d=600:s=720x1280","-c:v","libx264","-c:a","aac","-pix_fmt","yuv420p","output.mp4"],check=True)
