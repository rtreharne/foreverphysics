# ForeverPhysics production hosting runbook

This runbook deploys a new Frankfurt Render service beside any existing service. It does not modify the source SQLite file, and DNS remains on the existing service until the imported preview has been accepted.

## Architecture

- `foreverphysics-frankfurt`: paid Docker web service in Frankfurt.
- `foreverphysics-postgres-frankfurt`: paid managed PostgreSQL 17 database in Frankfurt.
- `/app/data/media`: 1 GB persistent disk for uploaded/imported media only.
- `/health/`: database-backed Render health check with no dependency on course data.
- WhiteNoise: immutable compressed static assets collected into the Docker image.
- `bin/render-pre-deploy.sh`: production checks and migrations before a release receives traffic.

The disk restricts the web service to one instance and prevents zero-downtime disk-backed deploys. Move media to object storage before adding web instances.

## Create the Render preview

1. Push the integration branch containing this Blueprint to GitHub.
2. In Render, choose **New > Blueprint**, connect `rtreharne/foreverphysics`, and select this branch.
3. Apply `render.yaml`. Do not attach the production domain in DNS yet.
4. Enter these prompted secrets in the Render dashboard:

   - `DJANGO_ADMIN_USERNAME`
   - `DJANGO_ADMIN_PASSWORD`
   - `CONTACT_EMAIL`
   - `OPENAI_API_KEY`

5. Confirm `DATABASE_URL` says it is managed by `foreverphysics-postgres-frankfurt`; never copy its value into Git.
6. Wait for the pre-deploy command and web deploy to succeed.
7. Open the generated `onrender.com` URL and `/health/`. The health response must be `{"status": "ok"}`.

The Blueprint deliberately uses a new Frankfurt service name because Render cannot change the region of an existing service or database.

## SQLite-to-PostgreSQL rehearsal

Perform this first against a disposable PostgreSQL database. Keep the application offline from the disposable target.

1. Record the source checksum and create a recoverable copy outside the repository:

   ```bash
   sha256sum standalone.sqlite3
   cp --preserve=all standalone.sqlite3 /secure/backup/foreverphysics-before-postgres.sqlite3
   sha256sum /secure/backup/foreverphysics-before-postgres.sqlite3
   ```

2. Set the disposable PostgreSQL connection and the copied SQLite source. Never point `LEGACY_SQLITE_PATH` at a database that another process is writing:

   ```bash
   export DATABASE_URL='postgresql://...disposable target...'
   export LEGACY_SQLITE_PATH='/secure/backup/foreverphysics-before-postgres.sqlite3'
   ```

3. Create the target schema from the committed migrations:

   ```bash
   python manage.py migrate --noinput
   python manage.py check
   python manage.py showmigrations --plan
   ```

4. Export application users and data from the copied SQLite database. The source alias is read-only for this operation. The exporter reports and replaces any SQLite NUL characters that PostgreSQL cannot store; it never alters the source:

   ```bash
   python manage.py export_legacy_data \
     --source legacy_sqlite \
     --output /secure/backup/foreverphysics-data.json
   ```

   Record the exporter object count and NUL replacement count in the cutover log. Review any replacement at its source record after import.

5. Import only into the empty, migrated target:

   ```bash
   python manage.py loaddata /secure/backup/foreverphysics-data.json
   python manage.py verify_database_copy --source legacy_sqlite --target default
   ```

6. Run deterministic tests and exercise teacher preview, student practice, demo mode, downloads, and admin on the disposable target.
7. Re-run `sha256sum` on the source copy and confirm it has not changed.
8. Delete the disposable target after the rehearsal is recorded.

Never run `flush`, `pgloader WITH include drop`, or `loaddata` against a PostgreSQL database that contains production data.

## Production data cutover

1. Create a final timestamped backup of SQLite and `media/`; record both checksums/file counts.
2. Put the old application into maintenance/read-only mode so its SQLite database stops changing.
3. Temporarily allow only the operator's public IP in the PostgreSQL **Inbound IP Rules** and obtain the external database URL from Render. The Blueprint normally has no public database access.
4. Repeat the rehearsed migration commands against the empty production PostgreSQL database.
5. Run `verify_database_copy`, Django checks, and the acceptance paths against the `onrender.com` preview.
6. Transfer the saved media tree to `/app/data/media` using the Render Shell/SFTP procedure, then compare file counts and sample downloads.
7. Remove the temporary PostgreSQL inbound rule.
8. Set or confirm the admin secrets only after the import, so startup does not create a conflicting user before `loaddata`.
9. Point Cloudflare DNS at the new Render service only after the preview and `/health/` pass.
10. Retain the old SQLite and media backups unchanged until at least one complete backup-and-restore cycle has succeeded on PostgreSQL.

## Rollback

Before DNS changes, rollback means leaving traffic on the old service. After DNS changes, stop writes on the new service, point DNS back to the old service, and preserve the PostgreSQL database for reconciliation. Do not attempt to merge two independently writable databases.

## Environment contract

Required production values:

- `DATABASE_URL`: injected from managed PostgreSQL.
- `DJANGO_SECRET_KEY`: generated by Render.
- `DJANGO_DEBUG=False`.
- `DJANGO_ALLOWED_HOSTS=.onrender.com,foreverphysics.com,www.foreverphysics.com`.
- `DJANGO_CSRF_TRUSTED_ORIGINS=https://*.onrender.com,https://foreverphysics.com,https://www.foreverphysics.com`.
- `REQUIRE_DATABASE_URL=True`.
- `RUN_MIGRATIONS_ON_STARTUP=False` because migrations run in pre-deploy.
- `MEDIA_ROOT=/app/data/media`.
- `FILE_UPLOAD_TEMP_DIR=/app/data/tmp/uploads`.

Keep credentials, database URLs, API keys, exported fixtures, SQLite copies, and database dumps outside Git.
