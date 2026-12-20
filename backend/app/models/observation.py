from dataclasses import dataclass


@dataclass
class Observation:
    country_code:str
    indicator_code:str
    year:int
    value:float | None
    data_source_id:int

    def __post_init__(self):
        if self.value is not None:
            if isinstance(self.value,bool) or not isinstance(self.value,(int,float)):
                raise ValueError('value should be numeric or None!!')
        if isinstance(self.year,bool) or not isinstance(self.year,(int)) or self.year <=0 or self.year>=2200:
                raise ValueError('year should be +ve numeric under 2200 !!')

        if not self.country_code.strip():
                raise ValueError("country_code cannot be empty")

        if not self.indicator_code.strip():
                        raise ValueError("indicator_code cannot be empty")

        if isinstance(self.data_source_id,bool) or not isinstance(self.data_source_id,(int)) or self.data_source_id <=0:
                        raise ValueError('data source id  should be +ve numeric !!')
                
        
                            