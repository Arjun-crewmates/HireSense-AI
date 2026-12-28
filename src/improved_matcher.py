
"""
Improved job matching engine for HireSense AI.

Features:
1. Weighted skill matching
2. Must-have and preferred skills
3. Explainable match score
4. Missing skill identification
5. Job ranking
"""

from src.matcher import text_similarity_scores

SKILL_WEIGHT = 0.8
TEXT_WEIGHT = 0.2

MUST_HAVE_WEIGHT = 2
PREFERRED_WEIGHT = 1


def normalize_skills(skills):
    """Convert skills into a consistent lowercase format."""
    return {
        str(skill).strip().lower(): str(skill).strip()
        for skill in (skills or [])
        if str(skill).strip()
    }


def weighted_skill_overlap(candidate_skills, job):
    """
    Calculate a weighted skill score.

    Must-have skills receive weight 2.
    Preferred skills receive weight 1.
    """

    candidate = normalize_skills(candidate_skills)

    must_have = normalize_skills(job.get("must_have_skills", []))
    preferred = normalize_skills(job.get("preferred_skills", []))
    all_skills = normalize_skills(job.get("skills", []))

    # If no priority categories exist, treat all job skills equally.
    if not must_have and not preferred:
        preferred = all_skills

    else:
        # Include uncategorized job skills as preferred skills.
        for key, value in all_skills.items():
            if key not in must_have and key not in preferred:
                preferred[key] = value

    matched_must = [
        value for key, value in must_have.items()
        if key in candidate
    ]

    missing_must = [
        value for key, value in must_have.items()
        if key not in candidate
    ]

    matched_preferred = [
        value for key, value in preferred.items()
        if key in candidate
    ]

    missing_preferred = [
        value for key, value in preferred.items()
        if key not in candidate
    ]

    total_weight = (
        len(must_have) * MUST_HAVE_WEIGHT
        + len(preferred) * PREFERRED_WEIGHT
    )

    earned_weight = (
        len(matched_must) * MUST_HAVE_WEIGHT
        + len(matched_preferred) * PREFERRED_WEIGHT
    )

    score = (
        (earned_weight / total_weight) * 100
        if total_weight else 0.0
     )
    return {
        "skill_score": round(score, 1),

        "matched_skills": matched_must + matched_preferred,
        "missing_skills": missing_must + missing_preferred,

        "matched_must_have": matched_must,
        "missing_must_have": missing_must,

        "matched_preferred": matched_preferred,
        "missing_preferred": missing_preferred,

        "essential_skills_complete": len(missing_must) == 0,

        "eligibility_warning": (
            f"Missing essential skills: {', '.join(missing_must)}"
            if missing_must
            else "All essential skills are satisfied."
        ),
    }




def rank_jobs_improved(
    resume_text,
    candidate_skills,
    jobs,
    min_score=0.0
):
    """Calculate explainable match scores and rank jobs."""

    descriptions = [
        job.get("description", "") or ""
        for job in jobs
    ]

    text_scores = text_similarity_scores(
        resume_text,
        descriptions
    )

    results = []

    for job, text_score in zip(jobs, text_scores):

        skill_result = weighted_skill_overlap(
            candidate_skills,
            job
        )

        skill_score = skill_result["skill_score"]

        if job.get("skills") or job.get("must_have_skills") or job.get("preferred_skills"):
            final_score = (
                SKILL_WEIGHT * skill_score
                + TEXT_WEIGHT * text_score
            )
        else:
            final_score = text_score

        result = {
            "job_id": job.get("job_id"),
            "job_title": job.get("job_title"),
            "company": job.get("company"),
            "category": job.get("category"),

            "match_percentage": round(final_score, 1),
            "skill_score": skill_score,
            "text_score": text_score,

            **skill_result
        }

        if result["match_percentage"] >= min_score:
            results.append(result)

    results.sort(
        key=lambda item: (
            -item["match_percentage"],
            item["job_title"] or ""
        )
    )

    return results
