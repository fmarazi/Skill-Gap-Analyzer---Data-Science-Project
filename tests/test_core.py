import pytest

from skillgap import analyze, extract_skills, load_taxonomy

T = load_taxonomy()


def test_aliases_accents_and_case():
    assert extract_skills("Kobo, ANALYSE DE DONNEES et cybersécurité", T) == {
        "KoboToolbox", "Data analysis", "Cybersecurity"}


def test_only_whole_terms_match():
    assert extract_skills("digital planning, excellent reporter", T) == set()
    assert "SQL" not in extract_skills("NoSQL", T)
    assert "R" not in extract_skills("R&D manager", T)


def test_line_breaks_and_hyphens_inside_a_term():
    assert extract_skills("Power\nBI and project-management", T) == {"Power BI", "Project management"}


def test_score_is_weighted_by_demand():
    r = analyze("Python", {"a": "Python, SQL", "b": "Python"}, T)
    assert r.score == 66.7
    assert r.missing == ["SQL"]
    assert r.per_job == {"a": 50.0, "b": 100.0}


def test_ad_without_known_skill_and_extra_skill():
    r = analyze("Excel", {"a": "Friendly person wanted"}, T)
    assert r.score == 0 and r.per_job == {"a": None} and r.extra == ["Excel"]


def test_no_jobs():
    with pytest.raises(ValueError):
        analyze("Python", {}, T)
