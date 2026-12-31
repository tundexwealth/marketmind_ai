
def build_marketing_prompt(product):
    features = "\n".join(
        f"- {feature}" for feature in product.features
    )

    return f"""
Create a compelling marketing campaign using
the following product information.

PRODUCT INFORMATION

Product name: {product.product_name}

Price: {product.price} {product.currency}

Features:
{features}

Target audience: {product.target_audience}

Marketing objective: {product.objective.value}

Marketing tone: {product.tone.value}


CONTENT GUIDELINES

1. Write an engaging product description
   highlighting the product's benefits.

2. Create three distinct and attention-grabbing
   advertising headlines.

3. Write a short, persuasive social media advert
   tailored to the specified audience.

4. Create a clear and compelling call to action.

5. Suggest relevant marketing keywords.
6. Make each advertising headline distinct.
   Use different marketing angles such as emotional appeal,
   product benefits, convenience, and purchase motivation.

7. Avoid unnecessary repetition of the product price.
   Include the price naturally where it strengthens
   the marketing message.

8. Make the social media advert conversational,
   engaging, and suitable for the target audience.

9. Ensure the keywords include a mixture of:
   - Product-specific keywords
   - Audience-related keywords
   - Feature-related keywords
   - Purchase-intent keywords

10. Avoid generic marketing clichés and unsupported
    product claims.

11. Make the content persuasive without sounding
    exaggerated or misleading.

IMPORTANT INSTRUCTIONS

- Understand the target audience before writing.
- Focus on benefits rather than simply repeating features.
- Adapt the language to the selected marketing tone.
- Make the content specific to the supplied product.
- Do not invent product features or unsupported claims.
- Use the supplied price and currency accurately.
- Do not include explanations outside the requested content.
"""
