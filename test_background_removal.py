
from pathlib import Path

from backend.app.services.background_removal_service import (
    remove_product_background
)


product_path = Path("image of a headset.jpg")

if not product_path.exists():
    raise FileNotFoundError(
        "Place your product photograph in the project root "
        "and name it image of a headset.jpg"
    )


# Read the original product photograph.
image_bytes = product_path.read_bytes()


# Remove its background.
result = remove_product_background(image_bytes)


# Save the transparent PNG.
output_path = Path("product_without_background.png")

output_path.write_bytes(result)

print("Background removal successful!")
print(f"Output saved to: {output_path}")
