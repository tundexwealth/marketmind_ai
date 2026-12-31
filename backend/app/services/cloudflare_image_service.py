
import os
import httpx

from pathlib import Path
from dotenv import load_dotenv


# Load environment variables
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)


class ImageGenerationError(Exception):
    """Raised when image generation fails."""


async def generate_image(prompt: str) -> dict:

    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")
    model_name = os.getenv(
        "CLOUDFLARE_IMAGE_MODEL",
        "@cf/black-forest-labs/flux-1-schnell"
    )

    if not account_id or not api_token:
        raise ImageGenerationError(
            "Cloudflare credentials are not configured."
        )

    if not prompt or not prompt.strip():
        raise ImageGenerationError(
            "An image generation prompt is required."
        )

    if len(prompt) > 2048:
        raise ImageGenerationError(
            "The image prompt cannot exceed 2048 characters."
        )

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/run/{model_name}"
    )

    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "prompt": prompt,
        "steps": 4
    }

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:

            response = await client.post(
                url,
                headers=headers,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            if not result.get("success"):
                raise ImageGenerationError(
                    f"Cloudflare rejected the request: "
                    f"{result.get('errors', [])}"
                )

            image_base64 = result.get("result", {}).get("image")

            if not image_base64:
                raise ImageGenerationError(
                    "Cloudflare returned no image data."
                )

            return {
                "image": image_base64,
                "mime_type": "image/jpeg"
            }

    except httpx.HTTPStatusError as error:
        raise ImageGenerationError(
            f"Cloudflare API error "
            f"{error.response.status_code}: "
            f"{error.response.text[:1000]}"
        ) from error

    except httpx.RequestError as error:
        raise ImageGenerationError(
            f"Could not connect to Cloudflare: {error}"
        ) from error
