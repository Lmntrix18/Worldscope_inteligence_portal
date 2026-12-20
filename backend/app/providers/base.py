# Line 1: Why are we importing ABC and abstractmethod?
# ABC provides a common abstraction that defines a contract. 
# Concrete providers must implement the required abstract methods before they can be instantiated.

from abc import ABC,abstractmethod
#from app.models.observation import Observation
from backend.app.models.provider_result import ProviderResult


# Line 2: What is DataProvider, and why does it inherit from ABC?
    #data provider here is an abstract class if we inherit from ABC it makes it a abstract class
class DataProvider(ABC):
    @abstractmethod
    
    # Line 3: Why are we using this decorator?
    #to tell that this is an abstract method 

      # Line 4: What is self? What are these parameters for?
      #self is reference for the current object we are passing 
    def fetch_observations(self,country_code:str,indicator_code:str,start_year:int,end_year:int)-> ProviderResult:

        pass
        # Line 5: Why is the method body empty?
        #abstract class dont have implementation they are supposed to be considered strict enforce templates


