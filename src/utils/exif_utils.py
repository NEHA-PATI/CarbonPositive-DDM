# src/utils/exif_utils.py
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

def get_exif(image_path):
    img = Image.open(image_path)
    exif_data = {}
    if not hasattr(img, "_getexif"):
        return exif_data
    info = img._getexif() or {}
    for tag, value in info.items():
        name = TAGS.get(tag, tag)
        exif_data[name] = value
    return exif_data
