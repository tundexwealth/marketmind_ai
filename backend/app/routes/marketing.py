
from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.marketing import (
    ProductInput,
    MarketingCampaign
)

from backend.app.services.llm_service import (
    generate_marketing_campaign,
    GeminiServiceError
)

router = APIRouter()

@router.get("/")
async def marketing_home():
    return {
        "message": "Welcome to MarketMind AI marketing service"
    }

@router.post(
    "/generate",
    response_model=MarketingCampaign,
    status_code=status.HTTP_200_OK
)
async def generate_campaign(product: ProductInput):

    try:
        campaign = await generate_marketing_campaign(product)

        return campaign

    except GeminiServiceError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error)
            
        ) 