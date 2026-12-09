class ApplicationSchema:
    """Validation contract for application API payloads."""

    VALID_STATUSES = ["Applied", "Shortlisted", "Selected", "Rejected"]

    @staticmethod
    def validate_status_change(data):
        status = data.get("status")
        if not status:
            return False, "Status is required."
        if status not in ApplicationSchema.VALID_STATUSES:
            return False, "Invalid status value."
        return True, None
