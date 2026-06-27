from pathlib import Path
import shutil
from PIL import Image, ImageOps


IMAGE_LEVELS = {
    "low": {
        "quality": 85,
        "max_dimension": 2600
    },
    "recommended": {
        "quality": 70,
        "max_dimension": 1800
    },
    "extreme": {
        "quality": 45,
        "max_dimension": 1200
    }
}


def resize_image_if_needed(image, max_dimension):
    width, height = image.size
    largest_side = max(width, height)

    if largest_side <= max_dimension:
        return image

    ratio = max_dimension / largest_side
    new_width = int(width * ratio)
    new_height = int(height * ratio)

    return image.resize((new_width, new_height), Image.Resampling.LANCZOS)


def compress_image_file(
    input_path,
    output_path,
    level="recommended",
    convert_to_webp=False
):
    input_path = Path(input_path)
    output_path = Path(output_path)

    settings = IMAGE_LEVELS.get(level, IMAGE_LEVELS["recommended"])

    quality = settings["quality"]
    max_dimension = settings["max_dimension"]

    image = Image.open(input_path)

    # Fix image rotation problems from phone photos
    image = ImageOps.exif_transpose(image)

    # Resize large images
    image = resize_image_if_needed(image, max_dimension)

    original_extension = input_path.suffix.lower()

    if convert_to_webp:
        final_output_path = output_path.with_suffix(".webp")

        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGB")

        image.save(
            final_output_path,
            "WEBP",
            quality=quality,
            method=6
        )

    elif original_extension in [".jpg", ".jpeg"]:
        final_output_path = output_path.with_suffix(".jpg")

        if image.mode != "RGB":
            image = image.convert("RGB")

        image.save(
            final_output_path,
            "JPEG",
            quality=quality,
            optimize=True,
            progressive=True
        )

    elif original_extension == ".png":
        final_output_path = output_path.with_suffix(".png")

        image.save(
            final_output_path,
            "PNG",
            optimize=True,
            compress_level=9
        )

    else:
        final_output_path = output_path.with_suffix(".jpg")

        if image.mode != "RGB":
            image = image.convert("RGB")

        image.save(
            final_output_path,
            "JPEG",
            quality=quality,
            optimize=True,
            progressive=True
        )

    # If the compressed file becomes bigger, keep the original
    if final_output_path.exists():
        original_size = input_path.stat().st_size
        new_size = final_output_path.stat().st_size

        if new_size >= original_size and final_output_path.suffix == input_path.suffix:
            shutil.copy2(input_path, final_output_path)

    return str(final_output_path)