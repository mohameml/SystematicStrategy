from __future__ import annotations
from math import exp 
from  typing import Union 
from datetime import date , datetime 
from  dataclasses import dataclass
from typing import Protocol

DateLike  = Union[date , datetime]


class RateProvider(Protocol) : 
    def get_risk_free_rate(self , start : DateLike , end : DateLike) -> float : 
        ...

@dataclass(frozen=True)
class ConstantRateProvider :
    r : float = 0.02 
    def get_risk_free_rate(self , start : DateLike , end : DateLike) -> float : 
        return self.r 



class DayCount : 
    SECONDS_IN_DAY = 86400.0
    SECONDS_IN_YEAR = 365 * 86400.0 


    @staticmethod
    def year_fraction_act_365f(start : DateLike , end : DateLike) -> float : 
        if end < start : 
            raise ValueError("end must be >= start")
        delta_seconds = (end - start).total_seconds() if isinstance(end , datetime) else (end - start).days* DayCount.SECONDS_IN_DAY
        return delta_seconds / DayCount.SECONDS_IN_YEAR
    





class CashDiscount :

    rate_provider : ConstantRateProvider = ConstantRateProvider()
    
    @staticmethod 
    def discount_factor(
        start : DateLike , 
        end : DateLike,
    ) -> float : 
        tau = DayCount.year_fraction_act_365f(start , end)
        r = CashDiscount.rate_provider.get_risk_free_rate(start  , end)

        return exp(-r * tau)
    
    @staticmethod
    def present_value(
        cash : float , 
        start : DateLike , 
        end : DateLike
    ) -> float:
        return cash*CashDiscount.discount_factor(start , end)



if __name__ == "__main__":
    curve = ConstantRateProvider()
    cash = 100 
    start = date(2020 , 1 , 1)
    end = date(2025 , 1  , 1)
    pv = CashDiscount.present_value(cash , start , end)
    print(f"the pv of {cash} at {start} in {end} is : {pv}")