"""Answer a question from passages, with the extra steps and checks that are switched on."""
import re

from ..config import settings
from . import answer_steps, code_math, fact_check, generator

SECOND_LOOK = """{prompt}

Your first answer was:
{reply}

Something may be off: {problem}.
Read the notes again and decide for yourself. If the answer is there, give only the answer. If it
really isn't, only say you don't know. Don't mention this check.
Final answer:"""


def _looks_off(question: str, reply: str, passages: list[tuple[str, str, int]]) -> str | None:
    """Say what the model should look at again, or None. The model decides, not this check."""
    plain = reply.replace("’", "'")
    if "don't know" in plain.lower():
        rest = [s for s in re.split(r"(?<=[.!?])\s+|\n", plain)
                if s.strip() and "don't know" not in s.lower()]
        return "it gives an answer and also says you don't know" if rest else None
    return fact_check.problem(
        question, reply, passages, worked_out=bool(code_math.operation(question)))


def answer(question: str, passages: list[tuple[str, str, int]]) -> tuple[str | None, str]:
    """Return (how it got there, answer). The first is None when nothing extra was done."""
    steps = []

    if settings.CODE_MATH and code_math.operation(question):
        raw = generator.complete(
            code_math.prompt(question, generator._format_passages(passages)), code_math.SCHEMA)
        worked_out, how = code_math.solve(question, raw, passages)
        steps.append(how)
        if worked_out:
            return "\n".join(steps), worked_out
        # Otherwise answer the usual way.

    reply = generator.generate_answer(question, passages)
    if settings.ANSWER_STEPS:
        worked, reply = answer_steps.split(reply)
        steps.append(worked)

    if settings.SECOND_LOOK:
        problem = _looks_off(question, reply, passages)
        if problem:
            steps += [f"Check: {problem}", f"First answer: {' '.join(reply.split())}"]
            reply = generator.complete(SECOND_LOOK.format(
                prompt=generator._build_task_prompt(question, passages), reply=reply, problem=problem))
    elif settings.FACT_CHECK and "don't know" not in reply.replace("’", "'").lower():
        problem = fact_check.problem(
            question, reply, passages, worked_out=bool(code_math.operation(question)))
        if problem:
            steps += [f"Check: {problem}", f"Rejected: {' '.join(reply.split())}"]
            reply = answer_steps.I_DONT_KNOW
    return "\n".join(steps) or None, reply
