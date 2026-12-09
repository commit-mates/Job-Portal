# Common Ground — Frontend

Responsive React + Vite frontend for the Jobs Portal application.

## Run locally

```bash
npm install
npm run dev
```

The Vite development server runs at `http://127.0.0.1:5173` and proxies `/api` requests to the backend at `http://127.0.0.1:8051` (see `vite.config.js`). Start the backend separately before signing in or registering.

## Production build

```bash
npm run build
npm run preview
```

## Notes

- The authentication screen uses a responsive split layout on desktop and a stacked layout on smaller screens.
- Existing authentication, candidate/recruiter selection, profile, dashboard, and API request logic is retained.
- First-login profile onboarding can now be completed immediately or skipped. A skipped state is remembered in this browser for that account; the profile can be completed later from the top-right profile icon.
- Job cards, job details, and the application form display the organization name when the jobs API returns `organization_name` (or a supported recruiter/organization object).
- Backend code and database files are intentionally not included in this frontend-only package.

## Backend compatibility note

The current backend's `Job.to_dict()` returns `recruiter_id` but does not return the recruiter's organization name. To populate the new organization label with real data, add this field to the dictionary returned by `backend/models/job.py`:

```python
"organization_name": self.recruiter.organization_name if self.recruiter else None,
```

The skip choice is stored in browser local storage because the current backend does not expose a profile-skip endpoint. If you need the skip choice to follow an account across different browsers/devices, add a server-side profile-skip field/endpoint.
