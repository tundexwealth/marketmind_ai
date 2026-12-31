
IMAGE_FORMATS = {
    "instagram_feed_portrait": {
        "name": "Instagram Portrait Feed",
        "platform": "Instagram",
        "width": 1440,
        "height": 1800,
        "description": "Portrait Instagram feed creative."
    },

    "instagram_square": {
        "name": "Instagram Square Feed",
        "platform": "Instagram",
        "width": 1080,
        "height": 1080,
        "description": "Square Instagram feed creative."
    },

    "facebook_feed_portrait": {
        "name": "Facebook Portrait Feed",
        "platform": "Facebook",
        "width": 1440,
        "height": 1800,
        "description": "Portrait Facebook feed creative."
    },

    "facebook_feed_square": {
        "name": "Facebook Square Feed",
        "platform": "Facebook",
        "width": 1080,
        "height": 1080,
        "description": "Square Facebook feed creative."
    },

    "tiktok_vertical": {
        "name": "TikTok Vertical",
        "platform": "TikTok",
        "width": 1080,
        "height": 1920,
        "description": "Full-screen vertical TikTok image creative."
    },

    "digital_flyer_portrait": {
        "name": "Digital Promotional Flyer",
        "platform": "General",
        "width": 1080,
        "height": 1350,
        "description": "Portrait promotional flyer for digital sharing."
    }
}


def get_image_format(format_id: str) -> dict:
    """Retrieve a supported image format."""

    image_format = IMAGE_FORMATS.get(format_id)

    if image_format is None:
        raise ValueError(
            f"Unsupported image format: {format_id}"
        )

    return image_format
