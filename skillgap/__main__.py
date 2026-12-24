import argparse
from pathlib import Path

from .core import DEFAULT_TAXONOMY, Result, analyze, load_taxonomy


def to_markdown(r: Result) -> str:
    def rows(skills):
        return [f"| {s} | {r.demand[s]}/{r.n_jobs} |" for s in skills] or ["| (none) | |"]

    head = ["| Skill | Ads asking for it |", "|---|---|"]
    jobs = [f"| {n} | {'no known skill' if v is None else f'{v:g}%'} |" for n, v in r.per_job.items()]
    return "\n".join([
        "# Skill gap report", "",
        f"**Match score: {r.score:g}%** across {r.n_jobs} job ads", "",
        "## Skills to learn first", "", *head, *rows(r.missing), "",
        "## Skills already covered", "", *head, *rows(r.matched), "",
        "## Match per job ad", "", "| Job ad | Match |", "|---|---|", *jobs, "",
        "Skills in the CV that no ad asks for: " + (", ".join(r.extra) or "none") + ".", "",
    ])


def save_chart(r: Result, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    skills = list(r.demand)[::-1]
    colors = ["#1f6f8b" if s in r.matched else "#e07a3f" for s in skills]
    fig, ax = plt.subplots(figsize=(8, 0.32 * len(skills) + 1.4))
    ax.barh(skills, [r.demand[s] for s in skills], color=colors)
    ax.set_xticks(range(r.n_jobs + 1))
    ax.set_xlabel("Number of job ads asking for the skill")
    ax.set_title(f"Skills in demand and gaps (match score {r.score:g}%)", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=[Patch(color="#1f6f8b", label="In the CV"),
                       Patch(color="#e07a3f", label="Missing")], loc="lower right", frameon=False)
    fig.savefig(path, dpi=150, bbox_inches="tight")


def main() -> None:
    p = argparse.ArgumentParser(prog="skillgap", description="Compare a CV with job ads.")
    p.add_argument("cv", type=Path, help="CV as a .txt or .md file")
    p.add_argument("jobs", type=Path, help="folder of job ads (.txt or .md)")
    p.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    p.add_argument("--output", type=Path, help="write the report here instead of the screen")
    p.add_argument("--chart", type=Path, help="also save a chart (.png)")
    a = p.parse_args()

    jobs = {f.stem: f.read_text(encoding="utf-8")
            for f in sorted(a.jobs.glob("*")) if f.suffix in {".txt", ".md"}}
    if not jobs:
        p.error(f"no .txt or .md job ad found in {a.jobs}")
    r = analyze(a.cv.read_text(encoding="utf-8"), jobs, load_taxonomy(a.taxonomy))
    report = to_markdown(r)
    if a.output:
        a.output.write_text(report, encoding="utf-8")
    else:
        print(report)
    if a.chart:
        save_chart(r, a.chart)


if __name__ == "__main__":
    main()
