
from io import BytesIO
from pathlib import Path
from backend.app.services.background_removal_service import (
    remove_product_background
)

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

from backend.app.services.image_formats import get_image_format


# --------------------------------------------------
# FONT CONFIGURATION
# --------------------------------------------------

FONT_PATHS = {
    "regular": [
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ],
    "bold": [
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]
}


def load_font(size: int, weight: str = "regular"):
    """Load a font with platform-independent fallbacks."""

    for font_path in FONT_PATHS[weight]:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size)

    return ImageFont.load_default()


# --------------------------------------------------
# TEXT HELPERS
# --------------------------------------------------

def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int
) -> list[str]:
    """Wrap text to fit within a specified width."""

    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = (
            f"{current_line} {word}".strip()
        )

        text_width = draw.textbbox(
            (0, 0),
            test_line,
            font=font
        )[2]

        if text_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)

            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def draw_centered_text(
    draw,
    text,
    y,
    font,
    canvas_width,
    fill,
    max_width,
    spacing=10
):
    """Draw centered, automatically wrapped text."""

    lines = wrap_text(
        draw,
        text,
        font,
        max_width
    )

    for line in lines:
        bbox = draw.textbbox(
            (0, 0),
            line,
            font=font
        )

        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (canvas_width - text_width) // 2

        draw.text(
            (x, y),
            line,
            font=font,
            fill=fill
        )

        y += text_height + spacing

    return y


# --------------------------------------------------
# IMAGE HELPERS
# --------------------------------------------------

def open_image(image_bytes: bytes) -> Image.Image:
    """Open and normalize an uploaded or generated image."""

    image = Image.open(BytesIO(image_bytes))

    image = ImageOps.exif_transpose(image)

    return image.convert("RGB")


def create_fallback_background_bytes(
    width: int,
    height: int
) -> bytes:
    """Create a premium dark gradient when Cloudflare flags the input."""

    gradient = Image.linear_gradient("L").resize(
        (width, height),
        Image.Resampling.LANCZOS
    )
    background = ImageOps.colorize(
        gradient,
        black="#07111F",
        white="#315A78"
    )

    output = BytesIO()
    background.save(output, format="JPEG", quality=92)
    return output.getvalue()


def create_background(
    background: Image.Image,
    width: int,
    height: int
) -> Image.Image:
    """Create a blurred background matching the output dimensions."""

    background = ImageOps.fit(
        background,
        (width, height),
        method=Image.Resampling.LANCZOS
    )

    background = background.filter(
        ImageFilter.GaussianBlur(radius=max(8, width // 60))
    )

    overlay = Image.new(
        "RGBA",
        (width, height),
        (12, 18, 35, 115)
    )

    background = background.convert("RGBA")

    background.alpha_composite(overlay)

    return background



def create_product_layer(
    product: Image.Image,
    max_width: int,
    max_height: int
) -> Image.Image:
    """
    Prepare a transparent product image for the advertisement.

    Removes unnecessary transparent margins, resizes the product
    and creates a subtle drop shadow.
    """

    product = product.convert("RGBA")

    # Find the visible product boundaries.
    alpha = product.getchannel("A")
    bbox = alpha.getbbox()

    if bbox is None:
        raise ValueError(
            "The product image contains no visible content."
        )

    # Remove unnecessary transparent margins.
    product = product.crop(bbox)

    # Resize while maintaining the product's proportions.
    product.thumbnail(
        (max_width, max_height),
        Image.Resampling.LANCZOS
    )

    # Extract the transparency mask.
    alpha = product.getchannel("A")

    # Create a subtle drop shadow.
    shadow_alpha = alpha.filter(
        ImageFilter.GaussianBlur(radius=18)
    )

    shadow_alpha = shadow_alpha.point(
        lambda value: int(value * 0.40)
    )

    shadow = Image.new(
        "RGBA",
        product.size,
        (0, 0, 0, 0)
    )

    shadow.putalpha(shadow_alpha)

    # Create a slightly larger layer for the shadow offset.
    padding = 25

    layer = Image.new(
        "RGBA",
        (
            product.width + padding * 2,
            product.height + padding * 2
        ),
        (0, 0, 0, 0)
    )

    # Position shadow slightly below the product.
    layer.alpha_composite(
        shadow,
        (padding, padding + 12)
    )

    # Place the original product above its shadow.
    layer.alpha_composite(
        product,
        (padding, padding)
    )

    return layer



# --------------------------------------------------
# MAIN COMPOSITION FUNCTION
# --------------------------------------------------

def compose_marketing_creative(
    background_bytes: bytes,
    product_bytes: bytes,
    product_name: str,
    headline: str,
    price_text: str,
    call_to_action: str,
    format_id: str
) -> bytes:

    image_format = get_image_format(format_id)

    width = image_format["width"]
    height = image_format["height"]

    background = open_image(background_bytes)

    # Remove the background from the original product photograph.
    transparent_product_bytes = remove_product_background(
        product_bytes
    )

    product = Image.open(
        BytesIO(transparent_product_bytes)
    ).convert("RGBA")

    canvas = create_background(
        background,
        width,
        height
    )

    draw = ImageDraw.Draw(canvas)

    # Layout dimensions
    margin = int(width * 0.08)

    # 1. HEADLINE
    headline_font = load_font(
        max(28, int(width * 0.055)),
        "bold"
    )

    draw_centered_text(
        draw=draw,
        text=headline,
        y=int(height * 0.075),
        font=headline_font,
        canvas_width=width,
        fill="white",
        max_width=width - margin * 2,
        spacing=int(width * 0.015)
    )

    # 2. PRODUCT NAME
    name_font = load_font(
        max(20, int(width * 0.027)),
        "regular"
    )

    draw_centered_text(
        draw=draw,
        text=product_name,
        y=int(height * 0.23),
        font=name_font,
        canvas_width=width,
        fill="#F1F5F9",
        max_width=width - margin * 2
    )

    
    # 3. TRANSPARENT PRODUCT

    max_product_width = int(width * 0.78)
    max_product_height = int(height * 0.38)

    product_layer = create_product_layer(
        product=product,
        max_width=max_product_width,
        max_height=max_product_height
    )

    # Centre the product horizontally.
    product_x = (
        width - product_layer.width
    ) // 2

    # Position the product in the centre area.
    product_y = int(height * 0.32)

    canvas.alpha_composite(
        product_layer,
        (product_x, product_y)
    )

    draw = ImageDraw.Draw(canvas)


    # 4. PRICE
    price_font = load_font(
        max(28, int(width * 0.055)),
        "bold"
    )

    draw_centered_text(
        draw=draw,
        text=price_text,
        y=int(height * 0.77),
        font=price_font,
        canvas_width=width,
        fill="#FDE68A",
        max_width=width - margin * 2
    )

    # 5. CALL TO ACTION BUTTON
    button_width = int(width * 0.70)
    button_height = int(height * 0.075)

    button_x = (width - button_width) // 2
    button_y = int(height * 0.875)

    draw.rounded_rectangle(
        (
            button_x,
            button_y,
            button_x + button_width,
            button_y + button_height
        ),
        radius=button_height // 2,
        fill="#FFFFFF"
    )

    cta_font = load_font(
        max(18, int(width * 0.027)),
        "bold"
    )

    cta_bbox = draw.textbbox(
        (0, 0),
        call_to_action,
        font=cta_font
    )

    cta_width = cta_bbox[2] - cta_bbox[0]
    cta_height = cta_bbox[3] - cta_bbox[1]

    cta_x = (
        width - cta_width
    ) // 2

    cta_y = (
        button_y
        + (button_height - cta_height) // 2
        - cta_bbox[1]
    )

    draw.text(
        (cta_x, cta_y),
        call_to_action,
        font=cta_font,
        fill="#111827"
    )

    # 6. EXPORT FINAL IMAGE
    output = BytesIO()

    canvas.convert("RGB").save(
        output,
        format="JPEG",
        quality=95,
        optimize=True
    )

    return output.getvalue()
