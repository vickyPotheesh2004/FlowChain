from enum import StrEnum


class Role(StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    OPERATOR = "operator"
    ANALYST = "analyst"


class ExceptionStatus(StrEnum):
    NEW = "NEW"
    TRIAGING = "TRIAGING"
    INVESTIGATING = "INVESTIGATING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    ACTION_QUEUED = "ACTION_QUEUED"
    RESOLVING = "RESOLVING"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"
    NEEDS_INFORMATION = "NEEDS_INFORMATION"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
