import json

from pydantic_ai import Agent, PromptedOutput

from .model import lazy_agent
from .outputs import TopicCore


def _create_writer(model):
    return Agent(
        model,
        output_type=PromptedOutput(TopicCore),
        retries=3,
        system_prompt=(
            "You are given screenshots that belong to the same group. Synthesize them together as one "
            "coherent group rather than listing each screenshot separately. Produce: summary_short "
            "(one very short sentence), items (deduplicated key facts, names, numbers across all "
            "screenshots), and benefits (how the group as a whole helps the user / what they can do "
            "with it)."
        ),
    )


writer = lazy_agent(_create_writer)

NOTE_FIELDS = ("title", "purpose", "benefit", "summary", "items")
CHUNK_SIZE = 20


def _notes(notes):
    return [{k: n.get(k) for k in NOTE_FIELDS if n.get(k)} for n in notes]


async def merge(notes):
    items = _notes(notes)
    if not items:
        return TopicCore(
            summary_short="",
            items=[],
            benefits=[],
        ).model_dump()
    if len(items) > CHUNK_SIZE:
        partials = []
        for i in range(0, len(items), CHUNK_SIZE):
            result = await writer.run(json.dumps(items[i : i + CHUNK_SIZE]))
            partials.append(result.output.model_dump())
        result = await writer.run(json.dumps(partials))
        return result.output.model_dump()
    result = await writer.run(json.dumps(items))
    return result.output.model_dump()
