from dataclasses import dataclass

@dataclass
class Indicator:
    code:str	
    name:str	
    domain:str	
    unit:str|None=None
    description:str|None=None

    def __post_init__(self):

        for field_name, field_value in [
            ("code", self.code),
            ("name", self.name),
            ("domain", self.domain)]:
            if not isinstance(field_value, str):
                raise ValueError(f"{field_name} must be a string")

            if not field_value.strip():
                raise ValueError(f"{field_name} cannot be empty")

        for field_name, field_value in [
            ("unit", self.unit),
            ("description", self.description)
            ]:
            if field_value is not None:
                if not isinstance(field_value, str):
                    raise ValueError(f"{field_name} must be a string or None")

                if not field_value.strip():
                    raise ValueError(f"{field_name} cannot be empty")

