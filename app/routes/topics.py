from fastapi import APIRouter, HTTPException

from ..schemas.summaries import SummaryIn, SummaryOut
from ..schemas.topics import DeleteTopicIn, DeleteTopicOut
from ..services import summaries
from ..services import topics as topic_service
from ..services.summaries import (
    SummaryBusyError,
    SummaryGenerationError,
    TopicNotFoundError,
)

router = APIRouter()


@router.delete("/api/topics/{topic_id}", response_model=DeleteTopicOut)
def delete_topic(topic_id: int, payload: DeleteTopicIn):
    try:
        return topic_service.delete_topic(topic_id, payload.delete_images)
    except topic_service.TopicNotFoundError:
        raise HTTPException(404, "Topic not found")
    except topic_service.ScanInProgressError:
        raise HTTPException(
            409, "A scan is running. Try again after the scan finishes."
        )
    except topic_service.InvalidImagePathError:
        raise HTTPException(400, "A screenshot path is outside the screenshot root.")
    except topic_service.ImageDeleteError:
        raise HTTPException(500, "Couldn't delete one or more screenshot files.")


@router.post("/api/topics/{topic_id}/summary", response_model=SummaryOut)
async def generate_summary(topic_id: int, payload: SummaryIn) -> dict:
    try:
        return await summaries.get_or_generate(
            topic_id, payload.level, payload.delete_images
        )
    except TopicNotFoundError:
        raise HTTPException(404, "Topic not found")
    except SummaryBusyError:
        raise HTTPException(
            409, "The topic is being updated. Try again after the scan finishes."
        )
    except topic_service.InvalidImagePathError:
        raise HTTPException(400, "A screenshot path is outside the screenshot root.")
    except SummaryGenerationError:
        raise HTTPException(502, "Couldn't generate the summary. Please try again.")
