import json 
from typing import Dict , Any 
from datetime import date , datetime
from dataclasses import dataclass , field , asdict 
from systematicstrategy.MarketData import DataFeed ,MarketData
from systematicstrategy.RiskFreeRateProvider import CashDiscount
Code = str 
Quantity =  float
Compositions = Dict[Code , Quantity]
Date = date 

@dataclass
class Portfolio : 
    date : Date  
    cash : float 
    quantities : Compositions 
    

    def get_value(self , data_feed : DataFeed ) -> float : 
        """
        V_t = sum_{i=1}^{n} q_{i}*S_^{i}(t) + cash*exp(-r(t - t_prec))
        """
        value = CashDiscount.present_value(self.cash , self.date , data_feed.date)
        for key in self.quantities : 
            value += self.quantities[key]*data_feed.price_list[key]
        return value 

    def get_size(self) -> int :
        return len(self.quantities)
    
    @classmethod
    def build_initial_portfolio_from_cash_only(cls , start_date : Date , initial_cash : float, codes : list[str]) -> "Portfolio" : 
        return cls(
            date=start_date,
            cash=initial_cash,
            quantities={
                code : 0 for code in codes
            }
        )
    
    @classmethod
    def build_initial_portfolio_uniform(
        cls , 
        start_date : Date , 
        initial_cash : float,
        assets : list[str],
        market_data : MarketData
    ) -> "Portfolio": 
        
        data_feed =  market_data.get_data_feed(start_date)
        quantities : Dict[str , float]  = {}
        weight = 1 / len(assets)
        invested = 0.0
        for code in assets : 
            quantities[code] = weight * initial_cash / data_feed.price_list[code]
            invested += quantities[code] * data_feed.price_list[code]
        cash  = initial_cash - invested

        return cls(
            date=start_date,
            cash=cash,
            quantities=quantities
        )

    @classmethod
    def  build_initial_portfolio_from_quantities(
        cls , 
        start_date : Date , 
        initial_cash : float,
        quantities : Dict[str , float],
        market_data : MarketData 
    ) -> "Portfolio" : 
        data_feed = market_data.get_data_feed(start_date)
        invested = 0.0 
        for code in quantities : 
            invested += quantities[code] * data_feed.price_list[code]
        cash = initial_cash - invested 

        return cls(
            date=start_date,
            cash=cash,
            quantities=quantities
        )
    
    @classmethod
    def  build_initial_portfolio_from_weights(
        cls , 
        start_date : Date , 
        initial_cash : float,
        weights : Dict[str , float],
        market_data : MarketData 
    ) -> "Portfolio" : 
        
        quantities : Dict[str , float] = {}
        data_feed = market_data.get_data_feed(start_date)
        invested = 0.0 
        for code in weights :
            quantities[code] = weights[code] * initial_cash / data_feed.price_list[code] 
            invested += quantities[code] * data_feed.price_list[code]
        cash = initial_cash - invested 

        return cls(
            date=start_date,
            cash=cash,
            quantities=quantities
        )

@dataclass
class PortfolioHistory : 
    history : Dict[date , Portfolio] = field(default_factory=dict)
    history_values : Dict[date , float] = field(default_factory=dict)

    def add_portfolio(self , portfolio : Portfolio) : 
        self.history[portfolio.date] = portfolio 
    
    def add_value(self , d : date , value : float) : 
        self.history_values[d] = value 


    def plot(self) : 
        import matplotlib.pyplot as plt 
        dates = sorted(self.history_values.keys())
        values =[self.history_values[d] for d in dates]

        plt.plot(dates , values)
        plt.xlabel("Dates")
        plt.ylabel("Value")
        plt.title("Portfolio Value Over time")
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()

        plt.show()

    def to_json(self) -> str : 
        json_data : Dict[str , Any] = {
            "history"  : {
                d.isoformat() : asdict(p)
                for d , p in self.history.items()
            },
            "history_values" : {
                d.isoformat() : v 
                for d , v in self.history_values.items()
            }
        }

        return json_data.dumps(json_data , indent=4)