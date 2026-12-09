from models.job import Job


def _normalized(value):
    """Normalize text for duplicate comparisons without considering description."""
    return " ".join(str(value or "").casefold().split())


class JobService:
    """Job-related business logic for recruiter flows."""

    @staticmethod
    def validate_job_payload(payload):
        required = ["title", "description", "skills", "location", "deadline"]
        missing = [field for field in required if not payload.get(field)]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        return True, None

    @staticmethod
    def find_duplicate(payload, recruiter_id, exclude_job_id=None):
        """Find an exact duplicate for this recruiter, ignoring description.

        Location, salary, experience and deadline are part of the identity, so
        changing any one of them permits a distinct posting.
        """
        query = Job.query.filter(Job.recruiter_id == recruiter_id)
        if exclude_job_id is not None:
            query = query.filter(Job.id != exclude_job_id)
        candidates = query.all()
        try:
            deadline = payload.get("deadline")
            if deadline:
                from datetime import datetime
                deadline = datetime.fromisoformat(str(deadline))
        except (TypeError, ValueError):
            deadline = None

        min_experience = payload.get("min_experience_years")
        if min_experience not in (None, ""):
            try:
                min_experience = float(min_experience)
            except (TypeError, ValueError):
                min_experience = None
        else:
            min_experience = None

        for job in candidates:
            same_core_fields = (
                _normalized(job.title) == _normalized(payload.get("title", job.title))
                and _normalized(job.skills) == _normalized(payload.get("skills", job.skills))
                and _normalized(job.location) == _normalized(payload.get("location", job.location))
                and _normalized(job.salary_range) == _normalized(payload.get("salary_range", job.salary_range))
                and job.min_experience_years == min_experience
            )
            same_deadline = deadline == job.deadline if deadline is not None else True
            if same_core_fields and same_deadline:
                return job
        return None

    @staticmethod
    def apply_filters(query, title=None, location=None, skills=None):
        if title:
            query = query.filter(Job.title.ilike(f"%{title}%"))
        if location:
            query = query.filter(Job.location.ilike(f"%{location}%"))
        if skills:
            query = query.filter(Job.skills.ilike(f"%{skills}%"))
        return query
