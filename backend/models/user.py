from datetime import datetime

from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="candidate")
    session_version = db.Column(db.Integer, nullable=False, default=0)
    profile_completed = db.Column(db.Boolean, nullable=False, default=False)

    # Candidate profile
    professional_title = db.Column(db.String(150))
    experience_years = db.Column(db.Float)
    current_company = db.Column(db.String(150))
    skills = db.Column(db.Text)
    location = db.Column(db.String(150))
    education = db.Column(db.String(150))
    linkedin_url = db.Column(db.String(255))
    bio = db.Column(db.Text)

    # Shared contact detail and recruiter profile
    phone = db.Column(db.String(30))
    designation = db.Column(db.String(150))
    organization_name = db.Column(db.String(180))
    organization_website = db.Column(db.String(255))
    organization_industry = db.Column(db.String(120))
    organization_size = db.Column(db.String(60))
    organization_address = db.Column(db.Text)
    organization_description = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    jobs = db.relationship("Job", back_populates="recruiter", cascade="all, delete-orphan")
    applications = db.relationship(
        "Application",
        back_populates="candidate",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "profile_completed": self.profile_completed,
            "professional_title": self.professional_title,
            "experience_years": self.experience_years,
            "current_company": self.current_company,
            "skills": self.skills,
            "location": self.location,
            "education": self.education,
            "linkedin_url": self.linkedin_url,
            "bio": self.bio,
            "phone": self.phone,
            "designation": self.designation,
            "organization_name": self.organization_name,
            "organization_website": self.organization_website,
            "organization_industry": self.organization_industry,
            "organization_size": self.organization_size,
            "organization_address": self.organization_address,
            "organization_description": self.organization_description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
