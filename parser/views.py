import io
import os
import re

from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.http import FileResponse, Http404

from .models import Resume, JobDescription
from .nlp_utils import compute_match_score


# ─────────────────────────────────────
# FILE TEXT EXTRACTION
# ─────────────────────────────────────

def extract_resume_text(uploaded_file):

    data = uploaded_file.read()

    filename = uploaded_file.name.lower()

    # PDF
    if filename.endswith(".pdf"):

        from PyPDF2 import PdfReader

        reader = PdfReader(io.BytesIO(data))

        text = ""

        for page in reader.pages:

            extracted = page.extract_text()

            if extracted:
                text += extracted + " "

        return text.strip()

    # DOCX
    elif filename.endswith(".docx"):

        import docx

        doc = docx.Document(io.BytesIO(data))

        return "\n".join(
            para.text for para in doc.paragraphs
        )

    # TXT
    return data.decode(
        "utf-8",
        errors="ignore"
    )


# ─────────────────────────────────────
# REGEX EXTRACTORS
# ─────────────────────────────────────

EMAIL_RE = re.compile(
    r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
)

PHONE_RE = re.compile(
    r"(\+?\d[\d\s\-().]{7,}\d)"
)


def extract_email(text):

    match = EMAIL_RE.search(text)

    return match.group(0) if match else ""


def extract_phone(text):

    for match in PHONE_RE.finditer(text):

        digits = re.sub(
            r"\D",
            "",
            match.group(0)
        )

        if 10 <= len(digits) <= 15:
            return match.group(0)

    return ""


def extract_name(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if not lines:
        return "Unknown"

    first_line = lines[0]

    # remove symbols
    first_line = re.sub(
        r"[^a-zA-Z\s]",
        "",
        first_line
    )

    return first_line[:50] or "Unknown"


# ─────────────────────────────────────
# HOME PAGE
# ─────────────────────────────────────

def home(request):

    jds = JobDescription.objects.all().order_by(
        "-created_at"
    )

    if request.method == "POST":

        action = request.POST.get("action")

        # ─────────────────────────
        # SAVE JOB DESCRIPTION
        # ─────────────────────────

        if action == "save_jd":

            title = request.POST.get(
                "jd_title",
                ""
            ).strip()

            content = request.POST.get(
                "jd_text",
                ""
            ).strip()

            if title and content:

                JobDescription.objects.create(
                    title=title,
                    content=content
                )

            return redirect("home")

        # ─────────────────────────
        # UPLOAD RESUMES
        # ─────────────────────────

        elif action == "upload_resumes":

            jd_id = request.POST.get(
                "selected_jd"
            )

            jd_obj = None
            jd_text = ""

            if jd_id:

                jd_obj = JobDescription.objects.filter(
                    pk=jd_id
                ).first()

                if jd_obj:
                    jd_text = jd_obj.content

            files = request.FILES.getlist(
                "files"
            )

            for file in files:

                try:

                    text = extract_resume_text(file)

                    if not text.strip():
                        continue

                    email = extract_email(text)

                    # prevent duplicates
                    if (
                        email
                        and Resume.objects.filter(
                            email=email,
                            job=jd_obj
                        ).exists()
                    ):
                        continue

                    # NLP RESULT
                    result = compute_match_score(
                        text,
                        jd_text
                    )

                    Resume.objects.create(

                        name=extract_name(text),

                        email=email,

                        phone=extract_phone(text),

                        resume_file=file,

                        job=jd_obj,

                        score=result["composite"],

                        tfidf_score=result[
                            "tfidf_pct"
                        ],

                        skill_score=result[
                            "skill_pct"
                        ],

                        keyword_score=result[
                            "keyword_pct"
                        ],

                        skills=" | ".join(
                            result["matched_skills"]
                        ),

                        missing_skills=" | ".join(
                            result["missing_skills"]
                        ),

                        extra_skills=" | ".join(
                            result["extra_skills"]
                        ),
                    )

                except Exception as e:

                    print(
                        "Resume Processing Error:",
                        str(e)
                    )

                    continue

            return redirect("results")

    return render(
        request,
        "parser/home.html",
        {
            "job_descriptions": jds
        }
    )


# ─────────────────────────────────────
# RESULTS PAGE
# ─────────────────────────────────────

def results(request):

    jd_id = request.GET.get("jd")

    resumes = Resume.objects.select_related(
        "job"
    ).order_by("-score")

    # filter by JD
    if jd_id and jd_id != "all":

        resumes = resumes.filter(
            job_id=jd_id
        )

    return render(
        request,
        "results/results.html",
        {
            "results": resumes,
            "job_descriptions":
                JobDescription.objects.all(),
        }
    )


# ─────────────────────────────────────
# DELETE RESUME
# ─────────────────────────────────────

@require_POST
def delete_resume(request, pk):

    resume = get_object_or_404(
        Resume,
        pk=pk
    )

    if resume.resume_file:

        resume.resume_file.delete(
            save=False
        )

    resume.delete()

    return redirect("results")


# ─────────────────────────────────────
# DELETE JD
# ─────────────────────────────────────

@require_POST
def delete_jd(request, pk):

    jd = get_object_or_404(
        JobDescription,
        pk=pk
    )

    Resume.objects.filter(
        job=jd
    ).delete()

    jd.delete()

    return redirect("home")


# ─────────────────────────────────────
# VIEW RESUME
# ─────────────────────────────────────

def view_resume(request, pk):

    resume = get_object_or_404(
        Resume,
        pk=pk
    )

    if not resume.resume_file:
        raise Http404

    path = resume.resume_file.path

    if not os.path.exists(path):
        raise Http404

    return FileResponse(
        open(path, "rb"),
        content_type="application/pdf"
    )