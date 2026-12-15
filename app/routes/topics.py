from fastapi import APIRouter, HTTPException

from ..schemas.summaries import SummaryIn, SummaryOut
from ..services import summaries
from ..services.summaries import (
    SummaryBusyError,
    SummaryGenerationError,
    TopicNotFoundError,
)

router = APIRouter()


@router.post("/api/topics/{topic_id}/summary", response_model=SummaryOut)
async def generate_summary(topic_id: int, payload: SummaryIn) -> dict:
    try:
        return await summaries.get_or_generate(topic_id, payload.level)
    except TopicNotFoundError:
        raise HTTPException(404, "Topic not found")
    except SummaryBusyError:
        raise HTTPException(
            409, "The topic is being updated. Try again after the scan finishes."
        )
    except SummaryGenerationError:
        raise HTTPException(502, "Couldn't generate the summary. Please try again.")
