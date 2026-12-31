
import os
import base64
from io import BytesIO
from pathlib import Path

import httpx
from PIL import Image, ImageOps, UnidentifiedImageError
from dotenv import load_dotenv


ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)


MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
REFERENCE_IMAGE_SIZE = (511, 511)


class ImageEditError(Exception):
    """Raised when product image editing fails."""


class ImageContentFlaggedError(ImageEditError):
    """Raised when Cloudflare rejects an input/output combination."""


def prepare_reference_image(image_bytes: bytes) -> bytes:
    """
    Validate and prepare an uploaded image for FLUX.2 Klein 4B.

    The model requires reference images to be smaller than
    512 x 512 pixels.
    """

    if not image_bytes:
        raise ImageEditError("The uploaded image is empty.")

    if len(image_bytes) > MAX_UPLOAD_SIZE:
        raise ImageEditError("The image cannot exceed 10 MB.")

    try:
        with Image.open(BytesIO(image_bytes)) as image:

            if image.format not in ("JPEG", "PNG", "WEBP"):
                raise ImageEditError(
                    "Only JPEG, PNG and WebP images are supported."
                )

            # Correct image orientation using EXIF metadata.
            image = ImageOps.exif_transpose(image)

            # Convert to RGB to ensure compatibility with JPEG.
            image = image.convert("RGB")

            # Resize while preserving the original aspect ratio.
            image.thumbnail(
                REFERENCE_IMAGE_SIZE,
                Image.Resampling.LANCZOS
            )

            # Encode the prepared image as JPEG.
            output = BytesIO()

            image.save(
                output,
                format="JPEG",
                quality=90,
                optimize=True
            )

            return output.getvalue()

    except UnidentifiedImageError as error:
        raise ImageEditError(
            "The uploaded file is not a valid image."
        ) from error

    except Image.DecompressionBombError as error:
        raise ImageEditError(
            "The uploaded image dimensions are too large."
        ) from error

    except OSError as error:
        raise ImageEditError(
            "Could not process the uploaded image."
        ) from error


def detect_image_mime_type(image_base64: str) -> str:
    """Identify the format of Cloudflare's generated image."""

    try:
        image_bytes = base64.b64decode(
            image_base64,
            validate=True
        )
    except Exception as error:
        raise ImageEditError(
            "Cloudflare returned invalid image data."
        ) from error

    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    if image_bytes.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    if image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP":
        return "image/webp"

    raise ImageEditError(
        "Cloudflare returned an unsupported image format."
    )


async def edit_product_image(
    prompt: str,
    image_bytes: bytes,
    width: int = 1024,
    height: int = 1024
) -> dict:

    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")

    model_name = os.getenv(
        "CLOUDFLARE_IMAGE_EDIT_MODEL",
        "@cf/black-forest-labs/flux-2-klein-4b"
    )

    if not account_id or not api_token:
        raise ImageEditError(
            "Cloudflare credentials are not configured."
        )

    if not prompt or not prompt.strip():
        raise ImageEditError(
            "An image editing prompt is required."
        )

    if not 256 <= width <= 1920 or not 256 <= height <= 1920:
        raise ImageEditError(
            "Image dimensions must be between 256 and 1920 pixels."
        )

    prepared_image = prepare_reference_image(image_bytes)

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/run/{model_name}"
    )

    headers = {
        "Authorization": f"Bearer {api_token}"
    }

    # Cloudflare expects multipart form data.
    files = {
        "input_image_0": (
            "product.jpg",
            prepared_image,
            "image/jpeg"
        )
    }

    data = {
        "prompt": prompt,
        "width": str(width),
        "height": str(height)
    }

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:

            response = await client.post(
                url,
                headers=headers,
                data=data,
                files=files
            )

            response.raise_for_status()

            result = response.json()

            if not result.get("success"):
                raise ImageEditError(
                    f"Cloudflare rejected the request: "
                    f"{result.get('errors', [])}"
                )

            image_base64 = (
                result.get("result", {}).get("image")
            )

            if not image_base64:
                raise ImageEditError(
                    "Cloudflare returned no generated image."
                )

            mime_type = detect_image_mime_type(image_base64)

            return {
                "image": image_base64,
                "mime_type": mime_type
            }

    except httpx.HTTPStatusError as error:
        # Keep Cloudflare's complete response body so API callers can see
        # the provider error code and description while debugging failures.
        response_text = error.response.text or "<empty response body>"

        if (
            "3030" in response_text
            or "output has been flagged" in response_text.lower()
        ):
            raise ImageContentFlaggedError(
                "Cloudflare flagged this prompt and input image "
                "combination. "
                f"HTTP {error.response.status_code}; "
                f"response body: {response_text}"
            ) from error

        raise ImageEditError(
            f"Cloudflare API error "
            f"{error.response.status_code}; "
            f"response body: {response_text}"
        ) from error

    except httpx.RequestError as error:
        raise ImageEditError(
            f"Could not connect to Cloudflare: {error}"
        ) from error
 
