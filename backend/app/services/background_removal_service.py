
from io import BytesIO
from functools import lru_cache

from PIL import Image, ImageOps, UnidentifiedImageError
from rembg import remove, new_session


class BackgroundRemovalError(Exception):
    """Raised when product background removal fails."""


MAX_IMAGE_SIZE = 15 * 1024 * 1024  # 15 MB

ALLOWED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP"
}


@lru_cache(maxsize=1)
def get_removal_session():
    """
    Create and reuse the background-removal model session.

    This avoids repeatedly loading the AI model for every request.
    """

    return new_session("isnet-general-use")


def remove_product_background(image_bytes: bytes) -> bytes:
    """
    Remove the background from a product photograph.

    Returns:
        PNG image bytes with a transparent background.
    """

    if not image_bytes:
        raise BackgroundRemovalError(
            "The uploaded image is empty."
        )

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise BackgroundRemovalError(
            "The image cannot exceed 15 MB."
        )

    try:
        # Validate and normalize the original image.
        with Image.open(BytesIO(image_bytes)) as image:

            if image.format not in ALLOWED_FORMATS:
                raise BackgroundRemovalError(
                    "Only JPEG, PNG and WebP images are supported."
                )

            if image.width * image.height > 25_000_000:
                raise BackgroundRemovalError(
                    "The image dimensions are too large."
                )

            image = ImageOps.exif_transpose(image)
            image = image.convert("RGBA")

            # Encode the normalized image.
            input_buffer = BytesIO()

            image.save(
                input_buffer,
                format="PNG"
            )

            normalized_image = input_buffer.getvalue()

        # Run AI background removal.
        result = remove(
            normalized_image,
            session=get_removal_session()
        )

        # Ensure the result is a valid transparent PNG.
        with Image.open(BytesIO(result)) as output_image:

            output_image = output_image.convert("RGBA")

            output_buffer = BytesIO()

            output_image.save(
                output_buffer,
                format="PNG",
                optimize=True
            )

            return output_buffer.getvalue()

    except BackgroundRemovalError:
        raise

    except UnidentifiedImageError as error:
        raise BackgroundRemovalError(
            "The uploaded file is not a valid image."
        ) from error

    except Exception as error:
        raise BackgroundRemovalError(
            f"Could not remove the product background: {error}"
        ) from error
