"""Add candidate screening and resume metadata columns to existing databases.

Run from the backend directory:
    python migrations/add_candidate_screening_fields.py

The migration is additive and safe to run more than once.
"""
from sqlalchemy import inspect, text

from app import create_app
from extensions import db


COLUMNS = {
    "jobs": {
        "min_experience_years": "FLOAT NULL",
    },
    "applications": {
        "years_experience": "FLOAT NOT NULL DEFAULT 0",
        "relevant_skills": "TEXT NULL",
        "highest_qualification": "VARCHAR(150) NULL",
        "notice_period": "VARCHAR(80) NULL",
        "expected_salary": "VARCHAR(120) NULL",
        "why_suitable": "TEXT NULL",
        "resume_original_filename": "VARCHAR(255) NULL",
        "resume_storage_filename": "VARCHAR(255) NULL",
        "resume_mime_type": "VARCHAR(120) NULL",
        "skills_match_score": "FLOAT NOT NULL DEFAULT 0",
        "matched_skills": "TEXT NULL",
        "missing_skills": "TEXT NULL",
        "experience_requirement_met": "BOOLEAN NULL",
    },
}


app = create_app()
with app.app_context():
    inspector = inspect(db.engine)
    for table_name, columns in COLUMNS.items():
        existing = {column["name"] for column in inspector.get_columns(table_name)}
        for column_name, column_type in columns.items():
            if column_name not in existing:
                db.session.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"))
                print(f"Added {table_name}.{column_name}")
    db.session.commit()
    print("Candidate screening migration completed.")
