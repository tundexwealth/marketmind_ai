
import asyncio
import os

from dotenv import load_dotenv
from google import genai
from google.genai.errors import ServerError
from google.genai import types
from pydantic import ValidationError
from pathlib import Path

from backend.app.schemas.marketing import (
    ProductInput,
    MarketingCampaign
)

from backend.app.prompts.marketing_prompt import (
    build_marketing_prompt
)


# Load environment variables
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

load_dotenv(ENV_FILE)


class GeminiServiceError(Exception):
    """Raised when Gemini fails to generate a campaign."""


def _empty_response_diagnostics(response) -> str:
    candidate = (
        response.candidates[0]
        if response.candidates
        else None
    )

    return (
        f"finish_reason={candidate.finish_reason if candidate else 'missing'}, "
        f"prompt_feedback={response.prompt_feedback or 'none'}"
    )


def _build_campaign_response_schema() -> types.Schema:
    string = types.Schema(type=types.Type.STRING)

    return types.Schema(
        type=types.Type.OBJECT,
        properties={
            "product_description": types.Schema(
                type=types.Type.STRING,
                description="Generated product description",
                min_length=20
            ),
            "headlines": types.Schema(
                type=types.Type.ARRAY,
                description="Exactly three advertising headlines",
                items=string,
                min_items=3,
                max_items=3
            ),
            "social_media_ad": types.Schema(
                type=types.Type.STRING,
                description="Generated social media advertisement",
                min_length=20
            ),
            "call_to_action": types.Schema(
                type=types.Type.STRING,
                description="A persuasive call to action",
                min_length=5
            ),
            "keywords": types.Schema(
                type=types.Type.ARRAY,
                description="Suggested marketing keywords",
                items=string,
                min_items=1,
                max_items=15
            )
        },
        required=[
            "product_description",
            "headlines",
            "social_media_ad",
            "call_to_action",
            "keywords"
        ]
    )


def _build_thinking_config(model_name: str) -> types.ThinkingConfig:
    if model_name.startswith("gemini-3.5"):
        return types.ThinkingConfig(
            thinking_level=types.ThinkingLevel.MINIMAL
        )

    return types.ThinkingConfig(
        thinking_budget=0
    )


async def generate_marketing_campaign(
    product: ProductInput
) -> MarketingCampaign:

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise GeminiServiceError(
            "Gemini API key is not configured."
        )

    if not model_name:
        raise GeminiServiceError(
            "Gemini model is not configured."
        )

    prompt = build_marketing_prompt(product)

    last_empty_response_diagnostics = None

    for attempt in range(3):
        try:
            async with genai.Client(api_key=api_key).aio as client:

                response = await client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "You are an expert marketing strategist "
                            "and advertising copywriter. "
                            "Create persuasive, accurate and "
                            "audience-focused marketing content."
                        ),
                        response_mime_type="application/json",
                        response_schema=_build_campaign_response_schema(),
                        temperature=0.7,
                        max_output_tokens=1500,
                        thinking_config=_build_thinking_config(model_name)
                    )
                )

            response_text = response.text
            if response_text:
                return MarketingCampaign.model_validate_json(response_text)

            last_empty_response_diagnostics = (
                _empty_response_diagnostics(response)
            )

        except ServerError as error:
            if attempt == 2:
                raise GeminiServiceError(
                    f"Gemini service unavailable after 3 attempts: {error}"
                ) from error

        except ValidationError as error:
            raise GeminiServiceError(
                f"Gemini returned content that failed validation: {error}"
            ) from error

        except GeminiServiceError:
            raise

        except Exception as error:
            raise GeminiServiceError(
                f"Unable to generate marketing campaign: {error}"
            ) from error

        await asyncio.sleep(2 ** attempt)

    raise GeminiServiceError(
        "Gemini returned an empty response after 3 attempts "
        f"({_empty_response_diagnostics(response)})"
    )
