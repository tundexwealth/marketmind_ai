
from fastapi import (
    APIRouter,
    HTTPException,
    UploadFile,
    File,
    Form
)

from backend.app.schemas.image import ImageGenerationRequest

from backend.app.services.cloudflare_image_service import (
    generate_image,
    ImageGenerationError
)

from backend.app.services.cloudflare_image_edit_service import (
    edit_product_image as edit_product_image_service,
    ImageEditError,
    ImageContentFlaggedError,
    MAX_UPLOAD_SIZE
)
import base64

from fastapi import Response
from starlette.concurrency import run_in_threadpool

from backend.app.prompts.image_prompt import (
    build_advertising_image_prompt
)

from backend.app.services.image_formats import (
    get_image_format
)

from backend.app.services.creative_service import (
    compose_marketing_creative,
    create_fallback_background_bytes
)
from backend.app.services.image_preprocessing_service import (
    prepare_reference_image
)
import json

from backend.app.prompts.image_prompt import (
    build_refinement_prompt
)



router = APIRouter(
    prefix="/api/v1/images",
    tags=["Image Generation"]
)


# EXISTING TEXT-TO-IMAGE ENDPOINT
@router.post("/generate")
async def generate_campaign_image(
    request: ImageGenerationRequest
):
    try:
        result = await generate_image(request.prompt)

        return {
            "success": True,
            "image": f"data:{result['mime_type']};base64,{result['image']}",
            "mime_type": result["mime_type"]
        }

    except ImageGenerationError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during image generation."
        ) from error


# NEW IMAGE-TO-IMAGE ENDPOINT
@router.post("/edit")
async def edit_campaign_image(
    image: UploadFile = File(...),
    prompt: str = Form(...),
    width: int = Form(1024),
    height: int = Form(1024)
):

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and WebP images are supported."
        )

    if not prompt.strip():
        raise HTTPException(
            status_code=422,
            detail="An image editing prompt is required."
        )

    if len(prompt) > 2000:
        raise HTTPException(
            status_code=422,
            detail="The prompt cannot exceed 2000 characters."
        )

    if not 256 <= width <= 1920 or not 256 <= height <= 1920:
        raise HTTPException(
            status_code=422,
            detail="Image dimensions must be between 256 and 1920 pixels."
        )

    try:
        image_bytes = await image.read(MAX_UPLOAD_SIZE + 1)

        if len(image_bytes) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="The uploaded image cannot exceed 10 MB."
            )
        # Normalize the uploaded image for Cloudflare.
        reference_image_bytes = prepare_reference_image(
            image_bytes
        )

        result = None

        for attempt in range(3):
            try:
                result = await edit_product_image_service(
                    prompt=prompt,
                    image_bytes=reference_image_bytes,
                    width=width,
                    height=height
                )
                break

            except ImageContentFlaggedError:
                if attempt == 2:
                    raise

        if result is None:
            raise ImageEditError(
                "Cloudflare did not return an edited image."
            )

        return {
            "success": True,
            "image": (
                f"data:{result['mime_type']};base64,"
                f"{result['image']}"
            ),
            "mime_type": result["mime_type"],
            "width": width,
            "height": height
        }

    except ImageEditError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during image editing."
        ) from error

    finally:
        await image.close()



@router.post("/create")
async def create_marketing_creative(
    image: UploadFile = File(...),

    product_name: str = Form(...),
    headline: str = Form(...),
    price_text: str = Form(...),
    call_to_action: str = Form(...),

    target_audience: str = Form(...),
    features: str = Form(...),

    format_id: str = Form(...),
    visual_style: str = Form("Premium modern commercial")
):

    # -----------------------------------------
    # 1. VALIDATE INPUT
    # -----------------------------------------

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and WebP images are supported."
        )

    required_fields = {
        "product_name": product_name,
        "headline": headline,
        "price_text": price_text,
        "call_to_action": call_to_action,
        "target_audience": target_audience,
        "features": features,
        "visual_style": visual_style
    }

    for field_name, value in required_fields.items():

        if not value.strip():
            raise HTTPException(
                status_code=422,
                detail=f"{field_name} cannot be empty."
            )

    if len(product_name) > 150 or len(headline) > 250:
        raise HTTPException(
            status_code=422,
            detail="Product name or headline is too long."
        )

    # Validate the selected format.
    try:
        selected_format = get_image_format(format_id)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    # -----------------------------------------
    # 2. READ ORIGINAL PRODUCT IMAGE
    # -----------------------------------------
    
    try:
        from backend.app.services.cloudflare_image_edit_service import (
            MAX_UPLOAD_SIZE
        )

        product_bytes = await image.read(
            MAX_UPLOAD_SIZE + 1
        )

        if len(product_bytes) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="The uploaded image cannot exceed 10 MB."
            )

        reference_image_bytes = prepare_reference_image(
            product_bytes
        )

        # -----------------------------------------
        # 3. BUILD IMAGE GENERATION PROMPT
        # -----------------------------------------

        image_prompt = build_advertising_image_prompt(
            product_name=product_name,
            features=features,
            target_audience=target_audience,
            visual_style=visual_style
        )

        # -----------------------------------------
        # 4. GENERATE ADVERTISING VISUAL
        # -----------------------------------------

        # Generate a background using the selected
        # format's approximate aspect ratio.

        width = selected_format["width"]
        height = selected_format["height"]

        scale = 1024 / max(width, height)

        model_width = max(
            256,
            round(width * scale / 16) * 16
        )

        model_height = max(
            256,
            round(height * scale / 16) * 16
        )

        fallback_reason = None

        try:
            generated_result = await edit_product_image_service(
                prompt=image_prompt,
                image_bytes=reference_image_bytes,
                width=model_width,
                height=model_height
            )

            generated_background_bytes = base64.b64decode(
                generated_result["image"],
                validate=True
            )

        except ImageContentFlaggedError:
            fallback_reason = "cloudflare-safety"
            generated_background_bytes = await run_in_threadpool(
                create_fallback_background_bytes,
                model_width,
                model_height
            )

        # -----------------------------------------
        # 5. COMPOSE FINISHED ADVERTISEMENT
        # -----------------------------------------

        final_image = await run_in_threadpool(
            compose_marketing_creative,

            background_bytes=generated_background_bytes,
            product_bytes=product_bytes,

            product_name=product_name,
            headline=headline,
            price_text=price_text,
            call_to_action=call_to_action,

            format_id=format_id
        )

        # -----------------------------------------
        # 6. RETURN DOWNLOADABLE IMAGE
        # -----------------------------------------

        response_headers = {
            "Content-Disposition":
                'attachment; filename="marketmind-creative.jpg"',
            "Cache-Control": "no-store"
        }

        if fallback_reason:
            response_headers["X-MarketMind-Fallback"] = fallback_reason

        return Response(
            content=final_image,
            media_type="image/jpeg",
            headers=response_headers
        )

    except HTTPException:
        raise

    except ImageEditError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "An unexpected error occurred while "
                "creating the marketing creative."
            )
        ) from error

    finally:
        await image.close()



@router.post("/refine")
async def refine_marketing_image(
    image: UploadFile = File(...),
    original_prompt: str = Form(...),
    refinement_instruction: str = Form(...),
    previous_refinements: str = Form("[]")
):
    """
    Refine a previously generated marketing image
    using the original uploaded product photograph.
    """

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and WebP images are supported."
        )

    if not original_prompt.strip():
        raise HTTPException(
            status_code=422,
            detail="The original prompt is required."
        )

    if not refinement_instruction.strip():
        raise HTTPException(
            status_code=422,
            detail="Please describe what you want to improve."
        )

    if len(original_prompt) > 5000:
        raise HTTPException(
            status_code=422,
            detail="The original prompt is too long."
        )

    if len(refinement_instruction) > 1000:
        raise HTTPException(
            status_code=422,
            detail="Refinement instructions cannot exceed 1000 characters."
        )

    # -----------------------------------------
    # 1. VALIDATE PREVIOUS REFINEMENTS
    # -----------------------------------------

    try:
        refinements = json.loads(previous_refinements)

        if not isinstance(refinements, list):
            raise ValueError("Expected a list.")

        if len(refinements) > 10:
            raise ValueError("Too many previous refinements.")

        if not all(
            isinstance(item, str)
            and item.strip()
            and len(item) <= 1000
            for item in refinements
        ):
            raise ValueError("Invalid refinement instruction.")

    except (json.JSONDecodeError, ValueError) as error:
        raise HTTPException(
            status_code=422,
            detail="Previous refinements must be a valid list of instructions."
        ) from error

    # -----------------------------------------
    # 2. READ ORIGINAL PRODUCT IMAGE
    # -----------------------------------------

    try:
        image_bytes = await image.read(MAX_UPLOAD_SIZE + 1)

        if len(image_bytes) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="The uploaded image cannot exceed 10 MB."
            )

        if not image_bytes:
            raise HTTPException(
                status_code=422,
                detail="The uploaded image is empty."
            )

        # -----------------------------------------
        # 3. NORMALIZE REFERENCE IMAGE
        # -----------------------------------------

        reference_image_bytes = prepare_reference_image(
            image_bytes
        )

        # -----------------------------------------
        # 4. BUILD REFINEMENT PROMPT
        # -----------------------------------------

        # A punctuation-only instruction (for example, ".") asks for no
        # additional change. With no prior refinements, rerun the original
        # edit prompt unchanged so this request matches /edit's prompt.
        has_refinement_text = any(
            character.isalnum()
            for character in refinement_instruction
        )

        if not refinements and not has_refinement_text:
            prompt = original_prompt.strip()
        else:
            prompt = build_refinement_prompt(
                original_prompt=original_prompt,
                refinement_instruction=refinement_instruction,
                previous_refinements=refinements
            )

        # -----------------------------------------
        # 5. CALL CLOUDFLARE IMAGE EDITING SERVICE
        # -----------------------------------------

        result = None

        for attempt in range(3):
            try:
                result = await edit_product_image_service(
                    prompt=prompt,
                    image_bytes=reference_image_bytes
                )
                break

            except ImageContentFlaggedError:
                if attempt == 2:
                    raise

        if result is None:
            raise ImageEditError(
                "Cloudflare did not return a refined image."
            )

        return {
            "success": True,
            "image": f"data:{result['mime_type']};base64,{result['image']}",
            "mime_type": result["mime_type"],
            "applied_instruction": refinement_instruction
        }

    except HTTPException:
        raise

    except ImageEditError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during image refinement."
        ) from error

    finally:
        await image.close()

