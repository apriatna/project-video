import subprocess
subprocess.run(["ffmpeg","-y","-loop","1","-i","storyboard.webp","-t","10","-vf","scale=720:1280,zoompan=z='min(zoom+0.001,1.2)':d=300:s=720x1280","-c:v","libx264","-pix_fmt","yuv420p","output.mp4"],check=True)
