# Deterministic test baseline — 25 August 2026

## Repository state

- Branch: `one-month-launch`
- Base: `2b2967b` (`main` and `origin/main` were synchronized)
- Unresolved merge markers: none
- Django system check: passed with no issues
- Django startup smoke test: development server started successfully and
  `/app/login/` returned HTTP 200 against the migrated temporary database
- The root URL returned its expected HTTP 404 on that empty database because the
  landing view requires the seeded `a-level-physics-ocr` demo course
- Model/migration drift: none (`makemigrations --check --dry-run`)
- Empty-database migration: all migrations through `standalone.0044` and
  `website.0002` applied successfully
- Current-schema copy: no pending migrations; SQLite integrity check returned
  `ok`
- The local `standalone.sqlite3` was not modified; migration checks used a fresh
  temporary database and a temporary copy

## Full-suite baseline

The existing suite was run with OpenAI configuration blank, heuristic content
fallback disabled, in-memory email, no Celery broker, eager Celery execution,
the question-builder loop disabled, and a temporary SQLite test database.

Result:

```text
Found 550 tests.
Ran 550 tests in 957.308s
FAILED (failures=67, errors=26)
```

This establishes 93 pre-existing failures and 457 passing tests before sprint
feature work. No application behaviour was relaxed to make older expectations
pass.

The failures cluster into these existing incompatibilities:

- Older question-generation fixtures now fail the stronger alignment,
  distractor-pattern, answer-length and scenario-based MAQ validation.
- Older tests still expect heuristic/type fallback where the integrated code now
  fails loudly or returns a different validated question type.
- Several mocks return string placeholders even though production tracing now
  reads `QuestionBankItem.question_type`.
- Numeric-feedback fixtures contain answer choices or constant expressions that
  the stricter numeric validator rejects.
- At least one validation-flow test patches a function at an import path that no
  longer exports it.
- A remaining group contains stale course-import, preview/practice session,
  validation and rendered-UI expectations.

One pre-existing test set `OPENAI_API_KEY="test-key"` and reached an unmocked
OpenAI path. `config.test_settings` now selects a test-only runner that blocks
unmocked outbound HTTP, making such gaps deterministic and visible without
changing application runtime behaviour.

## Reproduction command

```bash
env \
  DJANGO_SETTINGS_MODULE=config.test_settings \
  OPENAI_API_KEY= \
  BLOCK_CONTENT_HEURISTIC_FALLBACK_ENABLED=False \
  PREVIEW_WAQ_OPENAI_DRAFT_ENABLED=False \
  COURSE_IMPORT_ANALYSIS_OPENAI_CLEANUP=False \
  EMAIL_BACKEND=django.core.mail.backends.locmem.EmailBackend \
  CELERY_BROKER_URL= \
  CELERY_RESULT_BACKEND= \
  CELERY_TASK_ALWAYS_EAGER=True \
  QUESTION_BANK_BUILDER_LOOP_ENABLED=False \
  LOCAL_BACKGROUND_JOB_STRATEGY=thread \
  SQLITE_PATH=/tmp/foreverphysics-test-source.sqlite3 \
  .venv/bin/python manage.py test
```

All future sprint test comparisons should use this configuration and require no
new failures beyond this recorded baseline until the stale baseline failures are
repaired deliberately.
