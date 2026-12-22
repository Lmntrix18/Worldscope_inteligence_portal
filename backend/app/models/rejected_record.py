from dataclasses import dataclass
from typing import Any


@dataclass
class RejectedRecord:
    raw_record: Any
    page_number: int
    country_code: str
    indicator_code: str
    data_source_id: int
    error_type: str
    error_message: str