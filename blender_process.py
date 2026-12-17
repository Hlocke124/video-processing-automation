import bpy
import sys
import os

args = sys.argv[sys.argv.index("--") +1:]

input = args[0]
output = args[1]

bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene

editor = scene.sequence_editor_create()

video = editor.sequences.new_movie("Video", input, channel=1, frame_start=1)

#remove color
video.color_saturation = 0.0

#resolution
scene.render.resolution_x = video.elements[0].orig_width
scene.render.resolution_y = video.elements[0].orig_height
scene.render.resolution_percentage = 100

#range
scene.frame_start = 1
scene.frame_end = video.frame_final_end - 1

#output format
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"

scene.render.filepath = output

#blender video output
bpy.ops.render.render(animation=True)
