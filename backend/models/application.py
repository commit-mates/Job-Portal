from datetime import datetime

from extensions import db


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Applied")
    applied_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Candidate screening answers captured at application time.
    years_experience = db.Column(db.Float, nullable=False, default=0)
    relevant_skills = db.Column(db.Text, nullable=True, default="")
    highest_qualification = db.Column(db.String(150), nullable=False, default="")
    notice_period = db.Column(db.String(80), nullable=False, default="")
    expected_salary = db.Column(db.String(120), nullable=True)
    why_suitable = db.Column(db.Text, nullable=True, default="")

    # Store only a generated storage name; never expose a filesystem path.
    resume_original_filename = db.Column(db.String(255), nullable=False, default="")
    resume_storage_filename = db.Column(db.String(255), nullable=True, default="")
    resume_mime_type = db.Column(db.String(120), nullable=True)

    # Explainable screening information, not an automatic hiring decision.
    skills_match_score = db.Column(db.Float, nullable=False, default=0)
    matched_skills = db.Column(db.Text, nullable=True, default="")
    missing_skills = db.Column(db.Text, nullable=True, default="")
    experience_requirement_met = db.Column(db.Boolean, nullable=True)

    __table_args__ = (
        db.UniqueConstraint("job_id", "candidate_id", name="uq_candidate_job_application"),
    )

    job = db.relationship("Job", back_populates="applications")
    candidate = db.relationship("User", back_populates="applications")

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "candidate_id": self.candidate_id,
            "status": self.status,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
            "years_experience": self.years_experience,
            "relevant_skills": self.relevant_skills,
            "highest_qualification": self.highest_qualification,
            "notice_period": self.notice_period,
            "expected_salary": self.expected_salary,
            "why_suitable": self.why_suitable,
            "resume_filename": self.resume_original_filename,
            "resume_available": bool(self.resume_storage_filename),
            "resume_download_url": f"/api/applications/{self.id}/resume" if self.resume_storage_filename else None,
            "skills_match_score": self.skills_match_score,
            "matched_skills": [skill for skill in (self.matched_skills or "").split(",") if skill],
            "missing_skills": [skill for skill in (self.missing_skills or "").split(",") if skill],
            "experience_requirement_met": self.experience_requirement_met,
            "minimum_experience_years": self.job.min_experience_years if self.job else None,
        }
