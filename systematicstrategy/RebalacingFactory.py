from datetime import date 
from enum import Enum 
from abc import ABC

class IRebalacing(ABC) : 

    def is_rebalacing(self , t : date ) -> bool :
        ... 

class RebalacingRegular(IRebalacing) : 
    def __init__(self , periode : int ):
        self.periode = periode 
        self.count = 0 
    def is_rebalacing(self , t : date ) -> bool :
        if self.count == self.periode : 
            self.count = 0 
            return True 
        self.count += 1 
        return False 
    
class Weekday(Enum):
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6

class RebalacingWeekly(IRebalacing) : 
    def __init__(self , weekday : Weekday = Weekday.MONDAY ):
        self.weekday : Weekday = weekday 
    
    def is_rebalacing(self , date_ : date ) -> bool :
        return date_.weekday() == self.weekday.value