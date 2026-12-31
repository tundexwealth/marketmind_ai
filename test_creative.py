
from pathlib import Path

from backend.app.services.creative_service import (
    compose_marketing_creative
)


# Replace these paths with your actual image paths.
product_path = Path("image of a headset.jpg")
background_path = Path("backend/app/generated_advertisement.jpg")

product_bytes = product_path.read_bytes()
background_bytes = background_path.read_bytes()


result = compose_marketing_creative(
    background_bytes=background_bytes,
    product_bytes=product_bytes,
    product_name="Wireless Bluetooth Headphones",
    headline="Experience Sound Without Limits",
    price_text="NGN 35,000",
    call_to_action="ORDER NOW",
    format_id="instagram_square"
)


output_path = Path("test_advertisement.jpg")

output_path.write_bytes(result)

print(f"Creative generated successfully: {output_path}")
