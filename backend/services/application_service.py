import re
from datetime import datetime
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError
from werkzeug.utils import secure_filename


class ApplicationService:
    """Validation and screening helpers for candidate applications."""

    VALID_STATUSES = ["Applied", "Shortlisted", "Selected", "Rejected"]
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "doc", "docx"}
    MAX_RESUME_BYTES = 5 * 1024 * 1024

    @staticmethod
    def validate_status(status):
        if status not in ApplicationService.VALID_STATUSES:
            return False, "Invalid status value."
        return True, None

    @staticmethod
    def can_apply(job, candidate_id):
        if job.deadline < datetime.utcnow():
            return False, "This job application deadline has passed."
        if any(app.candidate_id == candidate_id for app in job.applications):
            return False, "You have already applied to this job."
        return True, None

    @staticmethod
    def validate_application_payload(form, resume):
        required_fields = {
            "years_experience": "Years of experience",
            "relevant_skills": "Relevant skills",
            "highest_qualification": "Highest qualification",
            "notice_period": "Notice period",
            "why_suitable": "Why you are suitable for this role",
        }
        missing = [label for key, label in required_fields.items() if not str(form.get(key, "")).strip()]
        if missing:
            return False, f"Please provide: {', '.join(missing)}."

        try:
            experience = float(form.get("years_experience"))
            if not 0 <= experience <= 60:
                raise ValueError
        except (TypeError, ValueError):
            return False, "Years of experience must be a number between 0 and 60."

        field_limits = {
            "relevant_skills": 3000,
            "highest_qualification": 150,
            "notice_period": 80,
            "expected_salary": 120,
            "why_suitable": 5000,
        }
        for field, limit in field_limits.items():
            if len(str(form.get(field, "")).strip()) > limit:
                return False, f"{field.replace('_', ' ').capitalize()} must be {limit} characters or fewer."
        if not resume or not resume.filename:
            return False, "Please upload your resume before submitting the application."

        original_name = secure_filename(resume.filename)
        extension = Path(original_name).suffix.lower().lstrip(".")
        if extension not in ApplicationService.ALLOWED_RESUME_EXTENSIONS:
            return False, "Resume must be a PDF, DOC, or DOCX file."

        resume.stream.seek(0, 2)
        size = resume.stream.tell()
        resume.stream.seek(0)
        if size == 0:
            return False, "The uploaded resume is empty."
        if size > ApplicationService.MAX_RESUME_BYTES:
            return False, "Resume must be 5 MB or smaller."

        header = resume.stream.read(8)
        resume.stream.seek(0)
        valid_signature = (
            (extension == "pdf" and header.startswith(b"%PDF-"))
            or (extension == "docx" and header.startswith(b"PK\x03\x04"))
            or (extension == "doc" and header.startswith(bytes.fromhex("D0CF11E0A1B11AE1")))
        )
        if not valid_signature:
            return False, "The file content does not match the selected resume format."
        return True, None

    @staticmethod
    def save_resume(resume, upload_folder, storage_config=None):
        original_name = secure_filename(resume.filename)[:255] or "resume"
        extension = Path(original_name).suffix.lower()
        storage_name = f"{uuid4().hex}{extension}"
        if storage_config and storage_config.get("bucket"):
            ApplicationService._s3_client(storage_config).upload_fileobj(
                resume.stream,
                storage_config["bucket"],
                storage_name,
            )
            return original_name, storage_name

        folder = Path(upload_folder)
        folder.mkdir(parents=True, exist_ok=True)
        resume.save(folder / storage_name)
        return original_name, storage_name

    @staticmethod
    def delete_resume(storage_name, upload_folder, storage_config=None):
        if storage_config and storage_config.get("bucket"):
            ApplicationService._s3_client(storage_config).delete_object(
                Bucket=storage_config["bucket"],
                Key=storage_name,
            )
            return
        (Path(upload_folder) / storage_name).unlink(missing_ok=True)

    @staticmethod
    def load_resume(storage_name, upload_folder, storage_config=None):
        if storage_config and storage_config.get("bucket"):
            try:
                response = ApplicationService._s3_client(storage_config).get_object(
                    Bucket=storage_config["bucket"],
                    Key=storage_name,
                )
            except ClientError as error:
                if error.response.get("Error", {}).get("Code") in ("NoSuchKey", "404"):
                    return None
                raise
            return BytesIO(response["Body"].read())

        resume_path = Path(upload_folder) / storage_name
        return resume_path if resume_path.is_file() else None

    @staticmethod
    def _s3_client(storage_config):
        return boto3.client(
            "s3",
            endpoint_url=storage_config["endpoint"],
            aws_access_key_id=storage_config["access_key"],
            aws_secret_access_key=storage_config["secret_key"],
            region_name=storage_config.get("region", "auto"),
        )

    @staticmethod
    def calculate_skill_match(required_skills, candidate_skills):
        def tokens(value):
            return {
                re.sub(r"\s+", " ", item.strip()).casefold(): item.strip()
                for item in re.split(r"[,;\n]", value or "")
                if item.strip()
            }

        required = tokens(required_skills)
        candidate = tokens(candidate_skills)
        matched_keys = [key for key in required if key in candidate]
        missing_keys = [key for key in required if key not in candidate]
        matched = [required[key] for key in matched_keys]
        missing = [required[key] for key in missing_keys]
        score = round((len(matched) / len(required)) * 100, 1) if required else 0.0
        return score, matched, missing
