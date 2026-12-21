#!/usr/bin/env python3

import argparse
import colorsys
import os
import re
import shutil
import struct
import subprocess

DIRS = [
    "actions", "apps", "categories", "devices", "emblems", "emotes",
    "mimetypes", "places", "preferences", "status", "ui"
]
BASE_COLORS = [
    "black", "blue", "brown", "cyan", "green", "grey", "magenta",
    "orange", "red", "violet", "yellow",
]
GENERATED_HUES = {
    "pink": 330,
    "teal": 165,
    "purple": 272,
    "lime": 92,
}
COLORS = BASE_COLORS + list(GENERATED_HUES)
NUM_GRADIENTS = 4

exclude = re.compile(r'^folder-(?:' + '|'.join(COLORS) + r')\.svg$')

parser = argparse.ArgumentParser(description="Recolor folder icons")
parser.add_argument("color", choices=COLORS, help="Target color")
parser.add_argument(
    "--list", action="store_true", help="List candidate files and exit")
args = parser.parse_args()

generated_template = None
template_color = args.color
if args.color in GENERATED_HUES:
    template_color = "blue"

template_path = f"places/folder-{args.color}.svg"
with open(f"places/folder-{template_color}.svg", "rb") as f:
    template = f.read().decode("utf-8")

patterns = [""] * NUM_GRADIENTS
replacements = [""] * NUM_GRADIENTS
for i in range(0, NUM_GRADIENTS):
    patterns[i] = re.compile((
            rf'<(?:linear|radial)Gradient\b'
            rf'(?=[^>]*\s+id="folderGradient{i+1})'
            rf'[^>]*>.*?'
            rf'</(?:linear|radial)Gradient>'
        ), re.S)
    replacements[i] = patterns[i].search(template).group()

    if args.color in GENERATED_HUES:
        hue = GENERATED_HUES[args.color] / 360

        def shift_stop(match):
            rgb = match.group(1)
            red, green, blue = (int(rgb[i:i + 2], 16) / 255 for i in (0, 2, 4))
            _, saturation, value = colorsys.rgb_to_hsv(red, green, blue)
            red, green, blue = colorsys.hsv_to_rgb(hue, saturation, value)
            shifted = "#" + "".join(
                f"{round(channel * 255):02x}" for channel in (red, green, blue))
            return f'stop-color="{shifted}"'

        replacements[i] = re.sub(
            r'stop-color="#([0-9a-fA-F]{6})"', shift_stop, replacements[i])

if args.color in GENERATED_HUES:
    generated_template = template
    for i in range(NUM_GRADIENTS):
        generated_template = patterns[i].sub(replacements[i], generated_template)

def recolor(svg):
    for i in range(NUM_GRADIENTS):
        svg = patterns[i].sub(replacements[i], svg)
    return svg

svg_files = []
png_files = {}
for d in DIRS:
    for filename in os.listdir(d):
        if not filename.endswith(".svg"):
            continue
        if exclude.match(filename):
            continue

        path = os.path.join(d, filename)
        if os.path.isfile(path) and not os.path.islink(path):
            with open(path, "rb") as f:
                svg = f.read().decode("utf-8")

            recolored = recolor(svg)
            if all(pattern.search(svg) for pattern in patterns):
                svg_files.append((path, recolored.encode("utf-8")))
                png_path = os.path.splitext(path)[0] + ".png"
                if os.path.isfile(png_path) and not os.path.islink(png_path):
                    png_files[png_path] = path

# The generic PNG is a regular file in the upstream theme, while folder.svg
# points to the selected color template. Keep the PNG in sync with that link.
if os.path.isfile("places/folder.png") and not os.path.islink("places/folder.png"):
    png_files["places/folder.png"] = "places/folder.svg"

if args.list:
    if generated_template is not None:
        print(template_path)
    for path, _ in svg_files:
        print(path)
    for path in png_files:
        print(path)
else:
    converter = shutil.which("rsvg-convert")
    if png_files and not converter:
        parser.error("rsvg-convert is required to update PNG icons")

    if generated_template is not None:
        with open(template_path, "wb") as f:
            f.write(generated_template.encode("utf-8"))

    if os.path.islink("places/folder.svg"):
        os.remove("places/folder.svg")
        os.symlink(f"folder-{args.color}.svg", "places/folder.svg")

    for path, contents in svg_files:
        with open(path, "wb") as f:
            f.write(contents)

    for png_path, svg_path in png_files.items():
        with open(png_path, "rb") as f:
            header = f.read(24)
        width, height = struct.unpack(">II", header[16:24])
        result = subprocess.run(
            [converter, "--width", str(width), "--height", str(height), svg_path],
            check=True,
            stdout=subprocess.PIPE,
        )
        with open(png_path, "wb") as f:
            f.write(result.stdout)
