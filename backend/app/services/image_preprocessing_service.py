from io import BytesIO

from PIL import Image, ImageOps


def prepare_reference_image(image_bytes: bytes) -> bytes:
    """
    Prepare an uploaded image for FLUX.2 Klein 4B.

    Keeps the original aspect ratio and ensures both
    dimensions are below 512 pixels.
    """

    with Image.open(BytesIO(image_bytes)) as image:

        # Correct orientation.
        image = ImageOps.exif_transpose(image)

        # Convert unsupported colour modes.
        if image.mode in ("RGBA", "LA"):
            rgba = image.convert("RGBA")

            background = Image.new(
                "RGBA",
                rgba.size,
                (255, 255, 255, 255)
            )

            background.alpha_composite(rgba)
            image = background.convert("RGB")
        else:
            image = image.convert("RGB")

        # Preserve aspect ratio.
        image.thumbnail(
            (511, 511),
            Image.Resampling.LANCZOS
        )

        output = BytesIO()

        image.save(
            output,
            format="JPEG",
            quality=90,
            optimize=True
        )

        return output.getvalue()