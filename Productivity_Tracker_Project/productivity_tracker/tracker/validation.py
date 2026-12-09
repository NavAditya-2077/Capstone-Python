"""Input validation and custom exceptions."""
from datetime import date, datetime

CATEGORIES = ["Study", "Work", "Personal", "Health", "Other"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]

MAX_TITLE_LEN = 80
MAX_MINUTES = 24 * 60
DATE_FORMAT = "%Y-%m-%d"


class TrackerError(Exception):
    """Base class for all application errors."""


class ValidationError(TrackerError):
    """Raised when user input is invalid."""


class TaskNotFoundError(TrackerError):
    """Raised when a task id does not exist."""


class StorageError(TrackerError):
    """Raised when the data file cannot be read or written."""


def _match_choice(value, choices, label):
    """Case-insensitive match against a list of allowed values."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label} is required.")
    for choice in choices:
        if choice.lower() == value.strip().lower():
            return choice
    raise ValidationError(f"{label} must be one of: {', '.join(choices)}.")


def validate_title(title):
    if not isinstance(title, str) or not title.strip():
        raise ValidationError("Title cannot be empty.")
    title = " ".join(title.split())
    if len(title) > MAX_TITLE_LEN:
        raise ValidationError(f"Title cannot exceed {MAX_TITLE_LEN} characters.")
    return title


def validate_category(category):
    return _match_choice(category, CATEGORIES, "Category")


def validate_priority(priority):
    return _match_choice(priority, PRIORITIES, "Priority")


def validate_status(status):
    return _match_choice(status, STATUSES, "Status")


def validate_date(value, label="Date", allow_past=True):
    """Return an ISO date string (YYYY-MM-DD) or raise ValidationError."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label} is required (format YYYY-MM-DD).")
    try:
        parsed = datetime.strptime(value.strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValidationError(
            f"{label} '{value}' is not a valid date. Use YYYY-MM-DD."
        ) from None
    if not allow_past and parsed < date.today():
        raise ValidationError(f"{label} cannot be in the past.")
    return parsed.isoformat()


def validate_minutes(value, label="Estimated minutes"):
    """Accept an int (or numeric string) between 1 and 1440."""
    if isinstance(value, bool):
        raise ValidationError(f"{label} must be a whole number.")
    try:
        minutes = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a whole number.") from None
    if minutes < 1 or minutes > MAX_MINUTES:
        raise ValidationError(f"{label} must be between 1 and {MAX_MINUTES}.")
    return minutes


def validate_task_id(value):
    try:
        task_id = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValidationError("Task id must be a whole number.") from None
    if task_id < 1:
        raise ValidationError("Task id must be positive.")
    return task_id


def today_str():
    return date.today().isoformat()
