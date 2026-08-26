# ForeverPhysics

ForeverPhysics is a Django-based product codebase with a standalone app at `/app/` for invite-based teacher and student workflows. The root URL `/` now serves the branded homepage and routes users into sign-in or dashboard flow.

## Stack

- Python 3.12+
- Django
- SQLite for local development
- SQLite for the initial single-service Render deployment
- Django templates
- Plain CSS
- Lightweight vanilla JavaScript
- OpenAI Python SDK for standalone content/question generation
- Docker
- WhiteNoise for static file serving

## Local setup

### Ubuntu or macOS

1. Create the virtual environment:

```bash
python3 -m venv .venv
```

2. Activate the virtual environment:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Copy the environment template:

```bash
cp .env.example .env
```

5. Edit `.env` and set the required environment variables:

```text
DJANGO_SECRET_KEY=replace-with-a-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_CSRF_TRUSTED_ORIGINS=
SQLITE_PATH=standalone.sqlite3
MEDIA_ROOT=media
DJANGO_ADMIN_USERNAME=
DJANGO_ADMIN_PASSWORD=
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4.1
OPENAI_QUESTION_MODEL=gpt-4.1
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
BLOCK_CONTENT_HEURISTIC_FALLBACK_ENABLED=False
CELERY_BROKER_URL=
CELERY_RESULT_BACKEND=
CELERY_TASK_ALWAYS_EAGER=False
CONTACT_EMAIL=replace-me@example.com
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=no-reply@foreverphysics.local
STANDALONE_ENABLE_MAGIC_LINKS=True
STANDALONE_ENABLE_SELF_ENROL=True
STANDALONE_INVITE_EXPIRY_HOURS=72
STANDALONE_MAGIC_LINK_EXPIRY_HOURS=72
LOCAL_BACKGROUND_JOB_PAUSE_SECONDS=1.0
LOCAL_BACKGROUND_JOB_STRATEGY=thread
COURSE_IMPORT_MAX_SELECTED_CHAPTERS=0
FILE_UPLOAD_TEMP_DIR=/tmp/foreverphysics-uploads
FILE_UPLOAD_MAX_MEMORY_SIZE=262144
PDF_IMPORT_MAX_FILE_SIZE_BYTES=209715200
```

6. Run migrations:

```bash
python manage.py migrate
```

If you are switching from the earlier marketing-site-only branch, use a fresh SQLite file for the standalone branch. The default local database path is `standalone.sqlite3`.

Uploaded files default to the local `media/` directory. Set `MEDIA_ROOT` only if you want those files written somewhere else.

7. Start the local development server:

```bash
python manage.py runserver
```

For low-CPU local or single-container deployments, heavy background jobs are paced through a single in-process queue when Celery is not configured. Increase `LOCAL_BACKGROUND_JOB_PAUSE_SECONDS` if PDF import or block creation still makes the app feel too busy. If a platform still struggles because the web process and background thread share the same tiny container, switch `LOCAL_BACKGROUND_JOB_STRATEGY=subprocess` so uploads dispatch detached management-command workers instead of running inside Gunicorn. Course-import block creation is chained one selected chapter at a time so larger selections can be accepted more safely on small instances.

8. If you want background processing for content ingestion and learning-objective generation, start a Celery worker and set a broker URL such as Redis in `.env`:

```bash
celery -A config worker --loglevel=info
```

If `CELERY_BROKER_URL` is left blank, the app will process uploads inline instead.

9. Run tests:

```bash
python manage.py test
```

Then open `http://127.0.0.1:8000/` or `http://127.0.0.1:8000/app/login/` to sign in.

## Notes

- Standalone learning objectives and block/course summaries use the OpenAI API when `OPENAI_API_KEY` is set. Generation failures are surfaced by default; set `BLOCK_CONTENT_HEURISTIC_FALLBACK_ENABLED=True` only when heuristic fallback is explicitly desired.
- The standalone app uses a custom Django user model plus course, enrolment, content-ingestion, question-bank, practice, and validation tables under the `standalone` app.
- Supported standalone upload types are `.html`, `.docx`, `.pdf`, `.txt`, `.R`, `.py`, `.ipynb`, `.Rmd`, `.md`, `.pptx`, and `.xlsx`.
- Standalone validation v1 currently generates printable PDF packs with QR identifiers; live scan/OMR capture is still a later step.
- `LTI 1.3 enabled. Integrate into your VLE seamlessly or use it as a standalone product.` is the canonical LTI/VLE positioning line for the project.
- The UI is designed to target WCAG 2.2 AA expectations for color contrast, focus visibility, keyboard access, and responsive readability. A final production release should still be checked with automated and manual accessibility audits.

## Render deployment

This repo includes:

- `Dockerfile`
- `bin/render-start.sh`
- `render.yaml`

These are set up for a Docker-based Render web service, managed PostgreSQL, and a media-only persistent disk in Frankfurt. See [the production hosting runbook](docs/production-hosting.md) for deployment and cutover instructions.

### Deploy from GitHub with a Render Blueprint

1. Push this repository to GitHub.
2. In Render, choose `New +` -> `Blueprint`.
3. Connect the GitHub repository.
4. Render will detect `render.yaml` and create the `foreverphysics-frankfurt` web service, the `foreverphysics-postgres-frankfurt` database, and a 1 GB media disk.
5. When prompted, provide values for:

```text
DJANGO_ADMIN_USERNAME
DJANGO_ADMIN_PASSWORD
CONTACT_EMAIL
OPENAI_API_KEY
```

6. Finish the Blueprint deploy.

### Runtime behavior on Render

- Render runs Django's production checks and database migrations as a pre-deploy command. A failed migration prevents the new release from receiving traffic.
- The container runs `python manage.py ensure_admin_user` after the pre-deploy phase.
- Static files are collected into the image and served by WhiteNoise.
- Relational data is stored in managed PostgreSQL through `DATABASE_URL`.
- Uploaded and imported files are stored at `/app/data/media`.
- Gunicorn binds to Render's `PORT` environment variable.
- `/health/` verifies that Django can query PostgreSQL without depending on course or demo data.
- The Blueprint uses `LOCAL_BACKGROUND_JOB_STRATEGY=subprocess` and stores upload temp files under `/app/data/tmp/uploads`.

### Admin login on Render

If `DJANGO_ADMIN_USERNAME` and `DJANGO_ADMIN_PASSWORD` are set, each startup will create or update that Django superuser automatically. You can then sign in at `/admin`.

The public domain in the Blueprint is `foreverphysics.com`. Keep DNS pointed at the current service until the PostgreSQL import and preview acceptance checks in the runbook pass.

The persistent disk is now used only for media. Because a Render disk attaches to one service instance, move media to object storage before horizontally scaling the web service.
