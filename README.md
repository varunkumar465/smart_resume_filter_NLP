# Smart Resume Filter 🎯

A Django app that uses NLP to match resumes against Job Descriptions.

## Features
- Upload multiple PDF/DOCX resumes at once
- Paste or save Job Descriptions
- NLP scoring: TF-IDF (45%) + Skill Match (35%) + Keyword Overlap (20%)
- Visual score breakdown with bars + skill tags
- Filter results by JD
- Delete resumes

## Setup

```bash
git clone https://github.com/varunkumar465/smart_resume_filter-.git
cd smart_resume_filter-

pip install -r requirements.txt

# Delete old db and migrations (first time only)
del db.sqlite3           # Windows
python manage.py migrate
python manage.py runserver
```

## Usage
1. Go to http://127.0.0.1:8000/
2. Paste a Job Description and click **Save JD**
3. Select that JD from the dropdown
4. Upload resumes (PDF/DOCX)
5. Click **Analyse Resumes** → view ranked results
