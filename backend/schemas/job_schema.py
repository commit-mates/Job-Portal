class JobSchema:
    """Validation contract for job API payloads."""

    @staticmethod
    def validate_create(data):
        required = ["title", "description", "skills", "location", "deadline"]
        missing = [field for field in required if not data.get(field)]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        return True, None
