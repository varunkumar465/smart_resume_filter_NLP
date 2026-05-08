from django.db import models


class JobDescription(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Resume(models.Model):
    # Basic info
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    resume_file = models.FileField(upload_to='resumes/')

    # JD link
    job = models.ForeignKey(
        JobDescription,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='resumes'
    )

    # NLP Scores (0-100)
    score = models.FloatField(default=0)          # composite
    tfidf_score = models.FloatField(default=0)
    skill_score = models.FloatField(default=0)
    keyword_score = models.FloatField(default=0)

    # Skill details (comma-separated strings)
    skills = models.TextField(blank=True)
    missing_skills = models.TextField(blank=True)
    extra_skills = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-score']

    def __str__(self):
        return f"{self.name} ({self.score}%)"
