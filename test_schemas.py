
from pydantic import ValidationError

from backend.app.schemas.marketing import (
    ProductInput,
    MarketingCampaign
)


# Test product input
product = ProductInput(
    product_name="Wireless Bluetooth Headphones",
    price=35000,
    currency="NGN",
    features=[
        "Noise cancellation",
        "Bluetooth 5.3",
        "30-hour battery life"
    ],
    target_audience="Students and young professionals",
    objective="promotional_campaign",
    tone="persuasive"
)

print("PRODUCT INPUT:")
print(product.model_dump())


# Test marketing campaign output
campaign = MarketingCampaign(
    product_description="Experience immersive sound with wireless headphones designed for everyday use.",
    headlines=[
        "Your Music. Your World. Zero Distractions.",
        "Sound That Keeps Up With You.",
        "Experience More. Charge Less."
    ],
    social_media_ad="Ready to upgrade your listening experience? Enjoy incredible sound wherever life takes you.",
    call_to_action="Get yours today!",
    keywords=[
        "Wireless headphones",
        "Noise cancellation",
        "Bluetooth headphones"
    ]
)

print("\nMARKETING CAMPAIGN:")
print(campaign.model_dump())


# Test invalid input
try:
    ProductInput(
        product_name="",
        price=-100,
        features=[],
        target_audience="Students",
        objective="random_objective"
    )
except ValidationError as error:
    print("\nVALIDATION ERROR:")
    print(error)
