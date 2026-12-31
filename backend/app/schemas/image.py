
from pydantic import BaseModel, Field, ConfigDict


class ImageGenerationRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    prompt: str = Field(
        min_length=5,
        max_length=2048,
        description="Description of the image to generate"
    )


class ImageEditOptions(BaseModel):
    """Options for generating an edited product advertisement."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    prompt: str = Field(
        min_length=10,
        max_length=2000,
        description="Instructions for transforming the uploaded product image."
    )

    width: int = Field(
        default=1024,
        ge=256,
        le=1920
    )

    height: int = Field(
        default=1024,
        ge=256,
        le=1920
    )