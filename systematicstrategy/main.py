"""
- Portfolio : 
    - cash : float 
    - compos : dict[str , float] // float : la quantité q_i 
    - get_value(t : date) -> V_t : 

- RiskFreerateProvider : 
    - CashDiscount 


- HistoricPortofolio : 
    - history : dict[date , Portfolio]    
    

- Startegy : 
    - attrb : portfolio , market_data 
    - methodes : update_compo() -> np.array 
    
- UniformStrategy : 
    - q_i <- V_t/(n S_{i}(t))

- MinVolTargetReturnStartegy : 
    - w <- argmin_{w}(w^T. Sigma. w) s.t w^T*mu >= mu_min
    - q_i <- w_i *V_t / (S_{i}(t))
    

- RebalancingTime : 
    - is_rebalancing(t : date)  -> bool 

    
- MarketData :
    - source : url_api | path_file_csv | db_path
    - getPrice(t : date , code : str) -> float 


- SystematicStrategyEngine : 
    - start_date 
    - end_date 
    - portfolio 
    - Reblacing  : ??
    - MarketData 
    - updateCompo  : ?? 
    - run() -> List[Outputdata]
"""

from datetime import date 
from systematicstrategy.MarketData import MarketData
from systematicstrategy.portfolio import Portfolio
from systematicstrategy.strategy import UniformStrategy
from systematicstrategy.RebalacingFactory import RebalacingRegular
from systematicstrategy.SystematicStrategyEngine import SystematicStrategyEngine 

def test() : 

    # =================== params :  ================
    # MarketData 
    path = "../data/us20_prices_2020_2025.json"
    market_data = MarketData(path)

    # Portfolio : 
    start_date = date(2020 , 1 , 2)
    cash = 1000 
    assets = [
        "AAPL",
        "MSFT",
        "AMZN",
        "GOOGL",
        "META",
        "NVDA",
        "TSLA",
        "JPM",
        # "JNJ",
        # "V",
        # "PG",
        # "XOM",
        # "UNH",
        # "HD",
        # "MA",
        # "DIS",
        # "PFE",
        # "KO",
        # "PEP",
        # "INTC"

    ]
    portfolio = Portfolio.build_initial_portfolio_from_cash_only(
        start_date=start_date , 
        initial_cash=cash,
        codes=assets 
    )

    # Strategy :
    strategy = UniformStrategy()

    # Rebalacing 
    rebalcing = RebalacingRegular(periode=3)

    # Time window : 
    # 2022-02-09 , 2025-12-31
    end_date = date(2025 , 12 , 31)

    # systematicEngin 
    systematic_strategy_engine = SystematicStrategyEngine(market_data)

    
    # res : 
    history = systematic_strategy_engine.run(
        start_date=start_date,
        end_date=end_date,
        init_portfolio=portfolio,
        strategy=strategy,
        rebalacing=rebalcing
    )
    # history.plot()


if __name__ == "__main__" : 
    test()