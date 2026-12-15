"""Save and verify the native EDSL notebook definition before printing."""
from pathlib import Path
import tempfile
def save_survey(source, path):
    """Save a native survey before rendering paper; accept legacy question-only JSON."""
    from edsl import Survey
    from edsl.questions.question_base import QuestionBase
    from edsl.instructions import Instruction, ChangeInstruction

    data = dict(source) if isinstance(source, dict) else {"questions": source}
    items = []
    for entry in data["questions"]:
        spec = dict(entry)
        kind = spec.get("edsl_class_name")
        if kind == "Instruction":
            items.append(Instruction.from_dict(spec))
        elif kind == "ChangeInstruction" or spec.keys() == {"keep", "drop"}:
            items.append(ChangeInstruction.from_dict(spec))
        else:
            spec.setdefault("question_type", "multiple_choice")
            spec.setdefault("question_text", spec["question_name"])
            for field in ("lines", "ruler_step", "ruler_decimals", "ruler_ticks", "ruler_mode"):
                spec.pop(field, None)
            if spec["question_type"] == "top_k" and "k" in spec:
                spec.update(min_selections=spec["k"], max_selections=spec.pop("k"))
            items.append(QuestionBase.from_dict(spec))
    complete = Survey(items).to_dict()
    complete.update({k: v for k, v in data.items() if k != "questions" and not k.startswith("inko_")})
    survey = Survey.from_dict(complete)
    # EDSL 1.0.9 omits ChangeInstruction's class tag in version-free .ep
    # storage, then cannot reopen it. Preserve the tag without changing scope.
    original_to_dict = survey.to_dict

    def serialize(*args, **kwargs):
        result = original_to_dict(*args, **kwargs)
        for item in result["questions"]:
            if item.keys() == {"keep", "drop"}:
                item["edsl_class_name"] = "ChangeInstruction"
        return result

    survey.to_dict = serialize
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        candidate = Path(tmp) / path.name
        survey.save(str(candidate))
        reopened = Survey.load(str(candidate))
        if reopened.to_dict() != survey.to_dict():
            raise ValueError("EDSL changed the survey during serialization")
        candidate.chmod(0o600)
        candidate.replace(path)
    return str(path)
