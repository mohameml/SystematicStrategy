from datetime import date 
from typing import Dict 


from systematicstrategy.MarketData import MarketData
from systematicstrategy.portfolio import Portfolio , PortfolioHistory
from systematicstrategy.RebalacingFactory import IRebalacing
from systematicstrategy.strategy import Strategy

class SystematicStrategyEngine : 
    
    def __init__(self , market_data :MarketData ):
        self.market_data : MarketData = market_data


    def run(
        self,
        start_date : date,
        end_date : date ,
        init_portfolio :Portfolio,
        strategy : Strategy,
        rebalacing : IRebalacing
    ) -> PortfolioHistory :
        
        dates = self.market_data.get_valid_dates(start_date , end_date)
        data_feed = self.market_data.get_data_feed(start_date)
        portfolio = init_portfolio

        history = PortfolioHistory()
        history.add_portfolio(init_portfolio)
        history.add_value(
            start_date , 
            init_portfolio.get_value(data_feed)
        )

        for date_ in dates : 
            data_feed = self.market_data.get_data_feed(date_)
            value_portfolio = portfolio.get_value(data_feed)
            history.add_value(date_ , value_portfolio)
            print(f"the value of portfolio {date_} is {value_portfolio}")
            if rebalacing.is_rebalacing(date_) :
                output = strategy.update_compo(date_ , portfolio , self.market_data)
                portfolio = Portfolio(date_ , output.new_cash , output.target_quantities)
                history.add_portfolio(portfolio)
        
        return history 


