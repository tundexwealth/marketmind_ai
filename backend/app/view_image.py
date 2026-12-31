
import json
import base64
from pathlib import Path

script_dir = Path(__file__).resolve().parent

with open(script_dir / "image_response.json", "r") as file:
    response = json.load(file)

image_data = response["image"].split(",", 1)[1]

image_bytes = base64.b64decode(image_data)

with open(script_dir / "generated_advertisement.jpg", "wb") as file:
    file.write(image_bytes)
 
print("Image saved successfully!")
