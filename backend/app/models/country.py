from dataclasses import dataclass

@dataclass
class Country:
    country_code:str
    name:str
    region:str|None=None
    income_group:str|None=None
    capital_city:str|None=None

    def __post_init__(self):
            
            if not isinstance(self.country_code, str):
                raise ValueError("country_code must be a string")

            if not isinstance(self.name, str):
                raise ValueError("name must be a string")


            for field_name, field_value in [
                    ("region", self.region),
                    ("income_group", self.income_group),
                    ("capital_city", self.capital_city)]:
                if field_value is not None and not field_value.strip():
                    raise ValueError(f"{field_name} cannot be empty")
    
            

