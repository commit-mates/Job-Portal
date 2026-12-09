class UserSchema:
    """Validation contract for user API payloads."""

    @staticmethod
    def validate_register(data):
        required = ["name", "email", "password", "role"]
        missing = [field for field in required if not data.get(field)]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        return True, None

    @staticmethod
    def validate_login(data):
        if not data.get("email") or not data.get("password"):
            return False, "Email and password are required."
        return True, None
