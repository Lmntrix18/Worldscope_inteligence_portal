from dataclasses import dataclass

@dataclass
class DataSource:
    source_id:int
    name:str
    website:str
    api_url:str
    license:str
    description:str| None=None


    def __post_init__(self):

        if isinstance(self.source_id, bool) or not isinstance(self.source_id, int) or self.source_id <= 0:
            raise ValueError("source_id must be a positive integer")

        for field_name, field_value in [
            ("name", self.name),
            ("website", self.website),
            ("api_url", self.api_url),
            ("license", self.license)]:
            if not isinstance(field_value, str):
                raise ValueError(f"{field_name} must be a string")

            if not field_value.strip():
                raise ValueError(f"{field_name} cannot be empty")

        if self.description is not None:
            if not isinstance(self.description, str):
                raise ValueError("description must be a string or None")

            if not self.description.strip():
                raise ValueError("description cannot be empty")



# Valid
#x=DataSource(1, "World Bank", "https://worldbank.org",
 #          "https://api.worldbank.org", "CC BY 4.0")

#print(x)
# Invalid source ID
#x=DataSource(-1, "World Bank", "https://worldbank.org",
 #          "https://api.worldbank.org", "CC BY 4.0")

#print(x)

# Invalid name
#x=DataSource(1, "", "https://worldbank.org","https://api.worldbank.org", "CC BY 4.0")

#print(x)

# Invalid description
#x=DataSource(1, "World Bank", "https://worldbank.org",
           #"https://api.worldbank.org", "CC BY 4.0", "")