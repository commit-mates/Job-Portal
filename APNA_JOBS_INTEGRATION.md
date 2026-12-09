# Apna jobs integration

Candidate job listings now combine the portal's recruiter-posted jobs with the public Apna feed. Apna listings carry an **APNA** label and an **Open** action that opens the application/job URL supplied by Apna in a new browser tab. They are external listings: candidates do not submit them through this portal, and they do not appear in the portal's local application tracker. Recruiter-created listings keep the existing in-portal details and application flow.

## Backend proxy

The backend exposes `GET /api/jobs/external/apna` (JWT-authenticated; candidate role only). It fetches:

`https://production.apna.co/user-profile-orchestrator/public/v1/jobs/?min_experience=0&page_size=25`

The proxy is used to avoid browser CORS restrictions and to keep the external API call out of the frontend. The frontend handles common response envelopes (`data`, `jobs`, `results`, `items`, etc.) and common application-link field names. If Apna changes its response schema, update `extractApnaRows` / `normalizeApnaJob` in `frontend/src/App.jsx` accordingly.

The Apna API could not be reached from the build environment during this update, so its live response schema and availability could not be verified here. The integration reports a temporary-load message if the external endpoint is unavailable; recruiter-posted jobs continue to load and work independently.
