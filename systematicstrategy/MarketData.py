import json
from typing import Dict 
from datetime import date 
# from abc import 
from dataclasses import dataclass

Path = str 
Code = str
Price = float
Date = date 
Data = Dict[date , Dict[Code , Price]]


@dataclass
class DataFeed : 
    date : Date 
    price_list : Dict[Code , Price]

class MarketData : 

    def __init__(self , path : Path):
        self.path = path 
        self.data : Data  = self._fetch_data(self.path)
    
    def _fetch_data(self , path : Path ) ->  Data :
        with open(path , "r" , encoding="utf-8") as file : 
            raw_data : dict[str , dict[str , float]] = json.load(file)
        
        data : Data = {
            date.fromisoformat(d) : prices for d , prices in raw_data.items() 
        }

        return data 
    
    def get_price_of_asset(self , t: Date  , code : Code) -> Price : 
        if t not in self.data : 
            raise ValueError(f"No data available for date {t}")
        price_list = self.data[t]
        if code not in price_list : 
            raise ValueError(f"Asset code {code} not found for date {t}")

        return price_list[code] 

    def get_data_feed(self , t : Date) -> DataFeed : 
        if t not in self.data : 
            raise ValueError(f"No data available for date {t}")
        
        price_list = self.data[t]
        return DataFeed(
            date=t, 
            price_list=price_list
        )
    
    def get_valid_dates(
        self , 
        start_date : date , 
        end_date : date , 
    ) -> list[date] : 
        return sorted(
            d for d in self.data.keys()
            if start_date <= d <= end_date
        )

if __name__ == "__main__":
    path = "../data/us20_prices_2020_2025.json"
    market_data : MarketData = MarketData(path)
    t = date(2020 , 1 , 2)
    code = "AAPL"
    price = market_data.get_price_of_asset(t , code)
    print(f"price of {code} at {t} is : {price}")
