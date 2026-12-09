
from datetime import datetime
from extensions import db

class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(120), nullable=False)
    salary_range = db.Column(db.String(80), nullable=True)
    min_experience_years = db.Column(db.Float, nullable=True)
    deadline = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    recruiter = db.relationship(
        "User",
        back_populates="jobs"
    )
    applications = db.relationship(
        "Application",
        back_populates="job",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "recruiter_id": self.recruiter_id,
            "organization_name": (
                self.recruiter.organization_name
                if self.recruiter
                else None
            ),
            "title": self.title,
            "description": self.description,
            "skills": self.skills,
            "location": self.location,
            "salary_range": self.salary_range,
            "min_experience_years": self.min_experience_years,
            "deadline": (
                self.deadline.isoformat()
                if self.deadline
                else None
            ),
            "created_at": (
                self.created_at.isoformat()
                if self.created_at
                else None
            ),
        }
