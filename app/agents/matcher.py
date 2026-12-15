from pydantic_ai import Agent, PromptedOutput

from .model import lazy_agent
from .outputs import TopicMatch


def _create_matcher(model):
    return Agent(
        model,
        output_type=PromptedOutput(TopicMatch),
        retries=2,
        system_prompt=(
            "Decide whether a proposed category/topic belongs to the same group as one of the existing "
            "groups. Merge similar sub-topics a user would want together (for example 'AWS IAM' and "
            "'AWS VPC' under an AWS study theme) and wording/case/space variants. Return the exact "
            "existing 'Category/Topic' string from the list, or 'NEW' if none fit."
        ),
    )


matcher = lazy_agent(_create_matcher)


async def match_topic(category, topic, existing):
    if not existing:
        return None
    try:
        result = await matcher.run(
            [f"Existing groups: {existing}", f"Proposed: {category}/{topic}"]
        )
        raw = result.output.match.strip().lower()
    except Exception:
        return None
    for pair in existing:
        if raw == pair.lower():
            return pair
    return None
