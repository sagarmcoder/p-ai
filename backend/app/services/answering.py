"""Answer a question from passages, with the extra steps and checks that are switched on."""
from ..config import settings
from . import answer_steps, code_math, fact_check, generator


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

    if settings.FACT_CHECK and "don't know" not in reply.replace("’", "'").lower():
        problem = fact_check.problem(
            question, reply, passages, worked_out=bool(code_math.operation(question)))
        if problem:
            steps += [f"Check: {problem}", f"Rejected: {' '.join(reply.split())}"]
            reply = answer_steps.I_DONT_KNOW
    return "\n".join(steps) or None, reply
