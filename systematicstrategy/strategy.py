from __future__ import annotations 
from dataclasses import dataclass 
from abc import ABC , abstractmethod
import numpy as np 
import cvxpy as cp 
from datetime import date 

from systematicstrategy.portfolio import Portfolio
from systematicstrategy.MarketData import MarketData , DataFeed



@dataclass(frozen=True)
class StrategyOutput : 
    t : date 
    target_weights : dict[str , float] 
    target_quantities : dict[str , float] 
    new_cash : float 
    meta : dict 



class Strategy(ABC) :

    @abstractmethod 
    def update_compo(self, t: date ,  portfolio : Portfolio , market_data : MarketData) -> StrategyOutput: 
        """compute target composition give current portfolio and market_data"""
        ... 

    def compute_new_cash(
        self , 
        new_quantities : dict[str , float] , 
        portfolio : Portfolio , 
        data_feed : DataFeed
    ) -> float : 
        total_value = portfolio.get_value(data_feed)
        invested_new = sum (
            new_quantities[code]*data_feed.price_list[code] 
            for code in new_quantities
        )
        return total_value - invested_new


class UniformStrategy(Strategy): 

    def update_compo(self, t : date , portfolio :Portfolio, market_data : MarketData):
        """
        - q_i <- V_t/(n S_{i}(t))  : 
            - V_t the value of portfolio 
            - n the size of portfolio 
            - S_{i}(t) the price of the iéme asset 
            - q_i the new target quantity of the iéme asset 
        - w_i <- 1/n 
        """
        data_feed = market_data.get_data_feed(t)
        v_t = portfolio.get_value(data_feed)
        size = portfolio.get_size()

        target_quantites =  {}
        target_weights =  {}
        meta = {
            "type" : "uniform",
            "value_of_portfolio" : float(v_t)
        }

        for code in data_feed.price_list : 
            price = data_feed.price_list.get(code) # S_{i}(t)
            target_quantites[code] = v_t / (size*price)
            target_weights[code] = 1 / size
        
        return StrategyOutput(
            t=t,
            target_weights=target_weights,
            target_quantities=target_quantites,
            new_cash=self.compute_new_cash(target_quantites , portfolio , data_feed),
            meta=meta
        )

class MinVolTargetReturnStrategy(Strategy):
    def __init__(self, mu_min : float , long_only : bool):
        self.mu_min : float = mu_min
        self.long_only : bool = long_only

    def update_compo(self, t : date ,  portfolio : Portfolio, market_data : MarketData):

        data_feed = market_data.get_data_feed(t)
        v_t = portfolio.get_value(data_feed)
        size = portfolio.get_size()

        # Estimation of  mu and sigma 
        mu = 0.0
        Sigma = 0.01 

        # optimisation engine : 
        w = cp.Variable(size)
        risk = cp.quad_form(w , Sigma)
        constraints = [
            cp.sum(w) == 1 , 
            mu @ w >= self.mu_min
        ]
        if self.long_only : 
            constraints.append(w >= 0)
        
        prob = cp.Problem(cp.Minimize(risk) , constraints)
        prob.solve()

        if w.value is None : 
            raise ValueError(f"Optimization failed : status={prob.status}")

        w_vec  = np.asarray(w.value).reshape(-1)
        # target_weights = {key}



        meta = {
            "type": "min_vol_target_return",
            "mu_min": float(self.mu_min),
            "status": prob.status,
            "objective": float(prob.value) if prob.value is not None else None,
        }



if __name__ == "__main__" : 
    path = "../data/us20_prices_2020_2025.json"
    market_data = MarketData(path)
    # Portfolio 
    start_date = date(2025 , 1 , 1)
    cash = 1000 # 1000 euro 
    assets = ["AAPL" ,"MSFT" , "AMZN"]
    portfolio = Portfolio.build_initial_portfolio_from_cash_only(start_date , cash ,assets)
    # Stratgey : 
    startegy = UniformStrategy()
    startegy.update_compo(start_date , portfolio , market_data)
