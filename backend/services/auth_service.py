class AuthService:
    """Authentication business rules for login and registration."""

    @staticmethod
    def validate_registration_payload(payload):
        required = ["name", "email", "password", "role"]
        missing = [field for field in required if not payload.get(field)]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        return True, None
