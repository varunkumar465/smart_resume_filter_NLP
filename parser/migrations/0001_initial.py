from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='JobDescription',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('content', models.TextField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name='Resume',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100)),
                ('email', models.EmailField(blank=True, max_length=254)),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('resume_file', models.FileField(upload_to='resumes/')),
                ('score', models.FloatField(default=0)),
                ('tfidf_score', models.FloatField(default=0)),
                ('skill_score', models.FloatField(default=0)),
                ('keyword_score', models.FloatField(default=0)),
                ('skills', models.TextField(blank=True)),
                ('missing_skills', models.TextField(blank=True)),
                ('extra_skills', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('job', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='resumes',
                    to='parser.jobdescription'
                )),
            ],
            options={'ordering': ['-score']},
        ),
    ]
