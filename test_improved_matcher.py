
from src.improved_matcher import rank_jobs_improved

jobs = [
    {
        "job_id": 1,
        "job_title": "Python Developer",
        "company": "ABC Tech",
        "category": "Development",
        "description": "Python SQL Excel software development",
        "must_have_skills": ["Python", "SQL"],
        "preferred_skills": ["Excel", "Power BI"]
    },
    {
        "job_id": 2,
        "job_title": "Data Analyst",
        "company": "XYZ Tech",
        "category": "Analytics",
        "description": "Python SQL Pandas Power BI data analysis",
        "must_have_skills": ["Python", "SQL", "Pandas"],
        "preferred_skills": ["Power BI", "Excel"]
    }
]

resume_text = "Python SQL Excel software development"

candidate_skills = ["Python", "SQL", "Excel"]

results = rank_jobs_improved(
    resume_text,
    candidate_skills,
    jobs
)

print("\n===== HIRESENSE AI JOB MATCHING RESULTS =====\n")

for result in results:
    print("Job:", result["job_title"])
    print("Company:", result["company"])
    print("Overall Match:", result["match_percentage"], "%")
    print("Skill Score:", result["skill_score"], "%")
    print("Text Score:", result["text_score"], "%")
    print("Matched Skills:", result["matched_skills"])
    print("Missing Skills:", result["missing_skills"])
    print("-" * 45)
