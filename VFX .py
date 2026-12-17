import ffmpeg
import argparse
import os
import datetime
import re
import json
import subprocess

p = argparse.ArgumentParser()

p.add_argument("--video", "-v", help="Video to import")

p.add_argument("--output", help="New video output")

#-Watermarking (WM) - name of file​
p.add_argument("--watermark", "-WM", action="store_true", help="Create watermark for video")

#-Add to video (AV) - either add intro or outro of source, black frames​
p.add_argument("--add", "-AV", action="store_true", help="Add intro or outro of source, black frames")

#-Thumbnail creation (TC) - 1280x720 (youtube default)​
p.add_argument("--thumbnail", "-TC", action="store_true", help="Add thumbnail")

#-Metadata export (ME)​
p.add_argument("--metadata", "-MD", action="store_true", help="Export metadata, use with renderFile")

#-Render File (RF) - Render new file out
p.add_argument("--renderFile", "-RF", action="store_true", help="Render new file out")

p.add_argument("--thirdParty", "-TP", action="store_true", help="Third party tool - Makes video grayscale")

args = p.parse_args()

#method for watermarking
def watermarking(in_file):
    video = fileRename(args.video)

    #create the new file
    watermark_text = os.path.splitext(video)[0]

    #Create text watermark
    watermark = in_file.video.drawtext(text=watermark_text, fontsize=40, y=10, x=10, fontfile="C:/Windows/Fonts/simhei.ttf", fontcolor="black")

    return watermark

#method for addToVideo
def addToVideo(video):
    probe = ffmpeg.probe(args.video)

    video_info = next(stream for stream in probe["streams"] if stream["codec_type"] == "video")

    #get width and height of video
    width = video_info["width"]
    height = video_info["height"]

    fps = video_info["avg_frame_rate"]

    #make 24 black frames
    black = ffmpeg.input(f"color=c=black:s={width}x{height}:r={fps}",f="lavfi")

    split = black.video.filter_multi_output("split")

    #make intro and outro
    intro = split[0].filter("trim", end_frame=24).filter("setpts", "PTS-STARTPTS")
    outro = split[1].filter("trim", end_frame=24).filter("setpts", "PTS-STARTPTS")

    video = video.filter("setpts", "PTS-STARTPTS")

    combined = ffmpeg.concat(intro,video,outro,v=1,a=0)

    return combined

#method for ThumbnailCreation
def thumbnailCreation():
    video = fileRename(args.video)

    in_file = ffmpeg.input(video)
    #make thumbnail
    name = os.path.splitext(fileRename(args.video))[0]
    output_file = name + "_thumbnail.png"

    thumbnail = in_file.video.filter("scale", 1280, 720)

    ffmpeg.output(thumbnail, output_file, vframes=1, update=1).run(overwrite_output=True)

#method for MetadataExport
def metadataExport(in_file):
    #Create a probe
    probe = ffmpeg.probe(in_file)

    name = os.path.splitext(in_file)[0]
    output_file = name + "_metadata.json"

    #Export metadata
    with open(output_file, "w") as f:
        json.dump(probe, f, indent=4)

#method for renderFile
def renderFile(): 
    in_file = ffmpeg.input(args.video)

    output_name = fileRename(args.video)

    if args.watermark:
        video = watermarking(in_file)
    else:
        video = in_file.video

    if args.add:
        video = addToVideo(video)

    if args.add:
        ffmpeg.output(video, output_name).run(overwrite_output=True)
    else:
        ffmpeg.output(video, in_file.audio, output_name).run(overwrite_output=True)

    ffmpeg.output(video, in_file.audio, output_name).run(overwrite_output=True)

#method for renaming file
def fileRename(path):

    date = datetime.datetime.now().strftime("%Y%m%d")

    base, ext = os.path.splitext(os.path.basename(path))

    name = re.split(r"\s*\(\d{8}\)", base)[0]
    name = re.sub(r"[^a-zA-Z0-9\s]", " ", name)
    name = "_".join(name.split()).title()

    return f"{name}_{date}_v01{ext}"

#method for 3rdPartyTool
def thirdPartyTool(): #Make blender method next
    input_file = fileRename(args.video)

    name = os.path.splitext(input_file)[0]
    output_file = name + "_grayscale.mp4"

    blender_path = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" # Change to your version and filepath of Blender

    #call blender
    subprocess.run([
        blender_path,
        "-b",
        "--python",
        "blender_process.py",
        "--",
        os.path.abspath(input_file),
        os.path.abspath(output_file)
    ], check=True)

    return output_file

out_file = fileRename(args.video) if args.video else None

if args.video and args.renderFile:
    renderFile()

if args.video and args.thumbnail:
    thumbnailCreation()

if args.video and args.thirdParty:
    thirdPartyTool()

if args.renderFile and args.metadata:
    metadataExport(out_file)

if args.video and not args.renderFile:
    print("No output, please run the --renderFile / -RF command")