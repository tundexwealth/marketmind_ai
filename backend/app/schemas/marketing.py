
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict, field_validator


class MarketingObjective(str, Enum):
    PROMOTIONAL_CAMPAIGN = "promotional_campaign"
    BRAND_AWARENESS = "brand_awareness"
    PRODUCT_LAUNCH = "product_launch"
    LEAD_GENERATION = "lead_generation"
    SALES_CONVERSION = "sales_conversion"


class MarketingTone(str, Enum):
    PROFESSIONAL = "professional"
    PERSUASIVE = "persuasive"
    FRIENDLY = "friendly"
    PLAYFUL = "playful"
    LUXURY = "luxury"


class ProductInput(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    product_name: str = Field(
        min_length=2,
        max_length=150,
        description="Name of the product"
    )

    price: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
        description="Product selling price"
    )

    currency: str = Field(
        default="NGN",
        pattern=r"^[A-Z]{3}$",
        description="Three-letter currency code"
    )

    features: list[str] = Field(
        min_length=1,
        max_length=15,
        description="List of product features"
    )

    target_audience: str = Field(
        min_length=3,
        max_length=200,
        description="Intended audience for the product"
    )

    objective: MarketingObjective

    tone: MarketingTone = MarketingTone.PERSUASIVE

    @field_validator("objective", "tone", mode="before")
    @classmethod
    def normalize_enum_input(cls, value):
        if isinstance(value, str):
            return value.strip().lower().replace("-", "_").replace(" ", "_")
        return value




class MarketingCampaign(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    product_description: str = Field(
        min_length=20,
        description="Generated product description"
    )

    headlines: list[str] = Field(
        min_length=3,
        max_length=3,
        description="Exactly three advertising headlines"
    )

    social_media_ad: str = Field(
        min_length=20,
        description="Generated social media advertisement"
    )

    call_to_action: str = Field(
        min_length=5,
        description="A persuasive call to action"
    )

    keywords: list[str] = Field(
        min_length=1,
        max_length=15,
        description="Suggested marketing keywords"
    )
