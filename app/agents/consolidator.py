import json

from pydantic_ai import Agent, PromptedOutput

from .model import lazy_agent
from .outputs import MergePlan


def _create_consolidator(model):
    return Agent(
        model,
        output_type=PromptedOutput(MergePlan),
        retries=2,
        system_prompt=(
            "Review these existing groups. Merge groups that belong to the same wider subject, course, "
            "project, or series that a user would want filed together — for example closely related "
            "sub-topics such as 'AWS IAM', 'AWS VPC', 'AWS EC2' and 'AWS RDS' should become one AWS "
            "group; also wording, spacing, and case variants. Each returned group is a list where the "
            "first string is a 'Category/Topic' canonical name for the merged group (a concise new name "
            "is fine) and the remaining strings are exact existing group names to merge into it. Return "
            "only groups with at least one existing member to merge. Return an empty list if nothing "
            "should merge."
        ),
    )


consolidator = lazy_agent(_create_consolidator)


async def consolidate(existing):
    if len(existing) < 2:
        return []
    try:
        result = await consolidator.run(json.dumps(existing))
    except Exception:
        return []
    lookup = {name.lower(): name for name in existing}
    used, merges = set(), []
    for group in result.output.groups:
        if len(group) < 2:
            continue
        canonical = str(group[0]).strip()
        if "/" not in canonical:
            continue
        members = []
        for name in group[1:]:
            match = lookup.get(str(name).strip().lower())
            if match and match not in used and match not in members:
                members.append(match)
        if members:
            used.update(members)
            merges.append((canonical, members))
    return merges
