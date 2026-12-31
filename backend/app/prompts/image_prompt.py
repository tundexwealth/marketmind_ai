
def build_advertising_image_prompt(
    product_name: str,
    features: str,
    target_audience: str,
    visual_style: str
) -> str:
    """
    Build a prompt for generating a product advertising visual.
    """

    return f"""
Create a professional commercial advertising photograph
for the following product:

Product: {product_name}

Product features: {features}

Target audience: {target_audience}

Visual direction: {visual_style}

Use the uploaded reference photograph to understand the
product and its visual identity.

Create an attractive advertising environment with:

- Professional commercial photography.
- Beautiful and realistic lighting.
- A visually appealing background.
- Appropriate colours and visual elements for the product.
- Realistic shadows and depth.
- A premium advertising aesthetic.

The product should remain recognizable and visually
consistent with the uploaded reference.

Do not include any text, prices, letters, logos,
watermarks or promotional typography.

Create a visually appealing advertising scene suitable
for a professional social media campaign.
""".strip()




def build_refinement_prompt(
    original_prompt: str,
    refinement_instruction: str,
    previous_refinements: list[str] | None = None
) -> str:
    """
    Build a concise prompt from the original direction and
    the specific changes requested by the customer.
    """

    previous_refinements = previous_refinements or []
    prompt_parts = [
        original_prompt.strip(),
    ]

    if previous_refinements:
        accepted_changes = "; ".join(
            instruction.strip()
            for instruction in previous_refinements
        )
        prompt_parts.append(
            f"Keep these prior requested changes: {accepted_changes}."
        )

    prompt_parts.append(
        f"Additional requested change: {refinement_instruction.strip()}."
    )
    prompt_parts.append(
        "Use the supplied product photograph as the product reference."
    )

    return "\n\n".join(prompt_parts)
