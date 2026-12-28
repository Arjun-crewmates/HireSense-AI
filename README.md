# 🎯 HireSense AI
## Live Demo

Try HireSense AI here: [Launch Application](https://hiresense-ai-arjun.streamlit.app)
## Application Preview

![HireSense AI Dashboard](hiresense-home.png)
### Intelligent Resume & Job Matching Platform

HireSense AI is a Python-based resume analysis and job recommendation application that helps candidates understand how their skills align with available job profiles.

Upload your resume, discover relevant skills, compare your profile against job descriptions, and identify the skills you need to improve.

## ✨ Features

- **Resume Parsing:** Upload PDF, DOCX and TXT resumes.
- **Automatic Skill Extraction:** Identify technical and professional skills from resume content.
- **Intelligent Job Matching:** Rank job profiles based on resume compatibility.
- **Weighted Skill Matching:** Give greater importance to essential skills than preferred skills.
- **Eligibility Insights:** Identify missing must-have skills for individual job profiles.
- **Job Recommendations:** Display ranked job matches with compatibility scores.
- **Custom Job Comparison:** Paste a job description to compare it against your resume.
- **Skill Gap Analysis:** Identify missing skills and suggested areas for improvement.
- **Job Board Management:** Add and remove job listings.
- **Analysis History:** Store and review previous resume analyses.
- **CSV Export:** Download job matching results.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| SQLite | Database management |
| Pandas | Data processing |
| Scikit-learn | TF-IDF and cosine similarity |
| pypdf | PDF text extraction |
| python-docx | DOCX text extraction |
| Pytest | Application testing |

## 🧠 How the Matching System Works

1. The user uploads a resume.
2. Resume text is extracted and processed.
3. Relevant skills are identified using a skill catalogue and matching rules.
4. Extracted skills are compared against job requirements.
5. Essential and preferred skills receive different weights.
6. TF-IDF and cosine similarity calculate textual similarity.
7. The application combines skill and text scores to rank job recommendations.

The matching system uses an 80:20 combination of skill matching and text similarity.

Essential skills receive a higher weight than preferred skills.

**Note:** Match percentages represent algorithmic compatibility scores, not the probability of receiving a job offer.

## 📂 Project Structure

```text
HireSense-AI/
│
├── app.py
├── run_cli.py
├── schema.sql
├── requirements.txt
├── requirements-dev.txt
├── README.md
│
├── src/
│   ├── analyzer.py
│   ├── database.py
│   ├── improved_matcher.py
│   ├── matcher.py
│   ├── resume_parser.py
│   └── skills.py
│
├── data/
│   └── sample_jobs.csv
│
├── sample/
│   └── sample_resume.txt
│
└── tests/
```

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd HireSense-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
pip install pytest
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🧪 Run Tests

```bash
python -m pytest -q
```

## ⚠️ Limitations

- Job recommendations currently use listings stored in the application's SQLite database.
- The application does not currently fetch live job vacancies from external job portals.
- Skill extraction depends on the existing skill catalogue.
- Scanned image-only PDFs may require OCR support.
- Matching scores are indicative and should not be interpreted as hiring predictions.

## 🔮 Future Improvements

- Integration with live job-search APIs.
- Semantic resume matching using sentence embeddings.
- Experience and education-based matching.
- Advanced analytics dashboard.
- OCR support for scanned resumes.
- Cloud deployment.

## 📌 Project Attribution

This project is a customized and extended implementation based on an existing resume-analysis and job-recommendation project.

Original project: https://github.com/ishwarya150/ai-resume-analyzer-job-recommendation-system

Additional modifications and features should be attributed accurately. Original code reuse and redistribution remain subject to the original author's permissions and applicable licensing terms.

---

**HireSense AI — Helping candidates discover opportunities through intelligent skill matching.**
