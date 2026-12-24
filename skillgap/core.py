import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TAXONOMY = Path(__file__).with_name("taxonomy.json")


@dataclass
class Result:
    n_jobs: int
    demand: dict[str, int]        # skill -> number of ads that ask for it
    matched: list[str]            # most requested first
    missing: list[str]            # most requested first
    extra: list[str]              # in the CV, asked for by no ad
    score: float                  # 0-100, weighted by demand
    per_job: dict[str, float | None]


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def load_taxonomy(path: str | Path = DEFAULT_TAXONOMY) -> dict[str, list[str]]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def extract_skills(text: str, taxonomy: dict[str, list[str]]) -> set[str]:
    """Return the skills whose name or alias appears as a whole term."""
    text = _normalize(text)
    found = set()
    for skill, aliases in taxonomy.items():
        for term in [skill, *aliases]:
            words = r"[\s-]+".join(map(re.escape, _normalize(term).split()))
            if re.search(rf"(?<![\w]){words}(?![\w+#&])", text):
                found.add(skill)
                break
    return found


def analyze(cv: str, jobs: dict[str, str], taxonomy: dict[str, list[str]]) -> Result:
    if not jobs:
        raise ValueError("At least one job ad is needed.")
    have = extract_skills(cv, taxonomy)
    wanted = {name: extract_skills(text, taxonomy) for name, text in jobs.items()}
    demand = Counter(s for skills in wanted.values() for s in skills)
    ranked = sorted(demand, key=lambda s: (-demand[s], s))
    total = sum(demand.values())
    return Result(
        n_jobs=len(jobs),
        demand={s: demand[s] for s in ranked},
        matched=[s for s in ranked if s in have],
        missing=[s for s in ranked if s not in have],
        extra=sorted(have - set(demand)),
        score=round(100 * sum(demand[s] for s in have) / total, 1) if total else 0.0,
        per_job={
            n: round(100 * len(s & have) / len(s), 1) if s else None
            for n, s in wanted.items()
        },
    )
