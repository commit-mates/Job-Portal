# Jobs Portal — Application, Profiles & Sessions

## Account Profiles & Session Management

The application now includes role-specific profile onboarding and server-side session invalidation.

## Candidate profile

After the first successful login, candidates must complete their profile with:

- Current role / professional title
- Years of experience (0–60)
- Skills (comma-separated)
- Preferred location
- Current company (optional)
- Education, phone, LinkedIn profile and short introduction (optional)

## Recruiter profile

After the first successful login, recruiters must provide:

- Organization name
- Industry
- Organization address
- Designation, website, organization size, phone and description (optional)

Both roles can edit their saved details at any time using the user/profile icon in the top-right corner. Profile completion is stored in the `users.profile_completed` column.

## Session behavior

- The frontend no longer trusts a cached user object when it starts. It validates the saved access token against `GET /api/auth/me` before showing the workspace.
- Previous-version tokens (which do not contain a session version) are rejected.
- The logout confirmation calls `POST /api/auth/logout`. The backend increments the account's session version, invalidating all previously issued access tokens for that account, including tokens in other browsers.
- The frontend clears its local token only after the backend confirms logout (or confirms the token is already unauthorized).

## Profile API

- `GET /api/auth/me` — validate the current session and return the current user/profile.
- `PUT /api/auth/profile` — create or update the role-specific profile.
- `POST /api/auth/logout` — invalidate active access tokens for the account.


This update adds a structured candidate application form, mandatory resume upload, recruiter-side application details, and a simple explainable skill-match assessment.

## Candidate experience

When a candidate clicks **Apply for this role**, they must provide:

- Years of relevant experience (0–60)
- Relevant skills (comma-separated)
- Highest educational qualification
- Notice period
- Why they are suitable for the role
- Resume file (required; PDF, DOC, or DOCX; maximum 5 MB)
- Expected salary (optional)

The submit button remains disabled until all required fields and a valid-size resume have been selected. The backend independently validates all fields and checks the file extension, file signature, and size.

## Recruiter experience

The recruiter opens **Applicants** for one of their own jobs and can view:

- Candidate name and email
- All answers supplied in the application form
- Skill-match percentage, matched skills, and missing listed skills
- Whether the candidate meets the minimum experience configured for the job
- A protected **Download resume** action
- Existing application status controls

Skill matching is an exact, case-insensitive comparison of comma/semicolon/newline-separated skill names. It is an indicative aid only and does not automatically reject candidates.

Recruiters can only view applicants and download resumes for jobs they own. Candidates can download only their own resume. Resume files are stored outside the frontend's public assets and are never exposed through a public static URL.

## Database setup from scratch

The SQLite database snapshots have been removed from this archive. On first startup, `db.create_all()` creates the complete schema, including candidate and recruiter profile fields. No migration is required for a fresh database.

If you use MySQL, create the empty database first (the application creates its tables, not the MySQL database itself):

```sql
CREATE DATABASE job_portal_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then set `DATABASE_URL` in `backend/.env` to your MySQL connection string. If you prefer SQLite for local development, leave `DATABASE_URL` unset; Flask-SQLAlchemy will create `backend/instance/job_portal.db` when the backend starts.

The old `migrations/add_candidate_screening_fields.py` file is retained only for installations upgrading a pre-existing database. It is not needed when starting with a newly created database.

The default private upload directory is `backend/uploads/resumes`. You can override it with `UPLOAD_FOLDER` in `backend/.env`. Keep this directory private and ensure the Flask process has write permission. The directory is excluded from Git.

For local development, create `backend/.env` from `backend/.env.example` and replace both secret values. The private `.env` file is intentionally excluded from Git.

## API changes

### Submit an application

`POST /api/applications/job/<job_id>` — authenticated candidate; `multipart/form-data`.

Fields: `years_experience`, `relevant_skills`, `highest_qualification`, `notice_period`, `expected_salary` (optional), `why_suitable`, and file field `resume`.

### Recruiter application review

`GET /api/applications/job/<job_id>` — authenticated recruiter who owns the job. Returns candidate details, all screening answers, skill-match assessment, resume filename, and protected download URL.

### Resume download

`GET /api/applications/<application_id>/resume` — authenticated candidate who owns the application or recruiter who owns the associated job.

### Candidate application history

`GET /api/applications/my` — now includes the screening answers and associated job summary for each application.

## Running the application

Backend setup for a fresh database:

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Tests

Run the backend test suite from the repository root with the backend directory on `PYTHONPATH`:

```bash
PYTHONPATH=backend pytest backend/tests/test_applications.py backend/tests/test_auth.py backend/tests/test_dashboard.py backend/tests/test_jobs.py
```

The application tests cover authentication, profile onboarding and editing, logout token invalidation, required screening data and resume upload, recruiter visibility, resume downloads, duplicate applications, status updates, and download authorization.

## Free-tier deployment (Render)

The repository includes a Render Blueprint in `render.yaml` for the Flask API and Vite static frontend. In Render, create a Blueprint from this repository and provide these values when prompted:

- `DATABASE_URL`: a PostgreSQL connection string from a persistent external provider (for example, Neon). The backend accepts `postgres://` and `postgresql://` URLs.
- `FRONTEND_ORIGINS`: the deployed frontend's full `https://...onrender.com` origin.
- `OBJECT_STORAGE_BUCKET`, `OBJECT_STORAGE_ENDPOINT`, `OBJECT_STORAGE_ACCESS_KEY`, and `OBJECT_STORAGE_SECRET_KEY`: credentials for a private S3-compatible bucket (for example, Cloudflare R2). Keep the bucket private; the API authorizes each resume download.

The Blueprint generates separate Flask and JWT secrets. Do not copy local `.env` values into Git. If object-storage variables are not configured, resumes use local disk, which is suitable only for development or a host with persistent storage.

On Render's free plans, the API can sleep after inactivity, the API filesystem is ephemeral, and the external provider may impose its own limits. Free Render services and datastores are not recommended for production-critical data; Render's free Postgres expires after 30 days. Use a paid, backed-up database and persistent object storage for production, and set `APP_ENV=production` with unique secrets. The health endpoint is `GET /api/health`.
