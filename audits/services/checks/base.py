from dataclasses import dataclass
from typing import Optional


class Status:
    PASS = "pass"
    WARNING = "warning"
    FAIL = "fail"


@dataclass
class CheckResult:
    name: str
    status: str
    description: str
    affected_element: Optional[str] = None
    recommendation: Optional[str] = None

    def to_dict(self):
        return {
            "name": self.name,
            "status": self.status,
            "description": self.description,
            "affected_element": self.affected_element,
            "recommendation": self.recommendation,
        }