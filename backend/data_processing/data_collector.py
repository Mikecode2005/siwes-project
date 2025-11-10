# data_collector.py
import asyncio
from typing import List, Dict
from historical_collector import HistoricalDataCollector
from price_collector import PriceCollector
from news_collector import NewsCollector
from datetime import datetime, timedelta
import numpy as np

class DataCollector:
    """Main orchestrator that coordinates all data collection sub-functions"""
    
    def __init__(self):
        self.historical_collector = HistoricalDataCollector()
        self.price_collector = PriceCollector()
        self.news_collector = NewsCollector()
        
    async def initialize(self):
        """Initialize all sub-collectors"""
        await self.historical_collector.initialize()
        await self.price_collector.initialize()
        await self.news_collector.initialize()
        print("✅ Data collector initialized with all sub-components")
        
    async def close(self):
        """Close all sub-collectors"""
        await self.price_collector.close()
        await self.news_collector.close()
        print("✅ Data collector closed")

    async def get_live_chart_data(self, days: int = 30, interval: str = "1h") -> List[Dict]:
        """Get complete chart data with historical data + live current price"""
        try:
            # Get base historical data
            base_data = self.historical_collector.get_historical_data(days, interval)
            
            if not base_data:
                print("❌ No historical data available")
                return []
            
            # Get current live price
            current_price = await self.price_collector.get_current_btc_price()
            current_time = datetime.now()
            
            # Update the dataset with current price
            updated_data = await self._update_with_live_price(base_data, current_price, current_time, interval)
            
            return updated_data
            
        except Exception as e:
            print(f"❌ Error getting live chart data: {e}")
            return self.historical_collector.get_historical_data(days, interval)

    async def _update_with_live_price(self, historical_data: List[Dict], current_price: float, 
                                    current_time: datetime, interval: str) -> List[Dict]:
        """Update historical data with current live price"""
        try:
            if not historical_data:
                return historical_data
            
            updated_data = historical_data.copy()
            last_point = updated_data[-1]
            last_point_time = datetime.fromisoformat(last_point['timestamp'].replace('Z', '+00:00'))
            
            # Determine if we should update last point or add new point based on interval
            interval_timedelta = self._get_interval_timedelta(interval)
            time_diff = current_time - last_point_time
            
            if time_diff < interval_timedelta:
                # Update the last data point
                updated_data[-1] = {
                    "timestamp": current_time.isoformat(),
                    "open": last_point['open'],
                    "high": max(last_point['high'], current_price),
                    "low": min(last_point['low'], current_price),
                    "close": current_price,
                    "volume": last_point['volume'],
                    "volume_btc": last_point.get('volume_btc', last_point['volume']),
                    "volume_currency": last_point.get('volume_currency', 0),
                    "weighted_price": current_price,
                    "adj_close": current_price
                }
                print(f"📊 Updated last {interval} data point with live price: ${current_price:,.2f}")
            else:
                # Add a new data point
                new_point = {
                    "timestamp": current_time.isoformat(),
                    "open": last_point['close'],
                    "high": current_price,
                    "low": current_price,
                    "close": current_price,
                    "volume": last_point['volume'],
                    "volume_btc": last_point.get('volume_btc', last_point['volume']),
                    "volume_currency": last_point.get('volume_currency', 0),
                    "weighted_price": current_price,
                    "adj_close": current_price
                }
                updated_data.append(new_point)
                print(f"📊 Added new {interval} data point: ${current_price:,.2f}")
            
            return updated_data
            
        except Exception as e:
            print(f"❌ Error updating with live price: {e}")
            return historical_data

    def _get_interval_timedelta(self, interval: str) -> timedelta:
        """Convert interval string to timedelta"""
        interval_map = {
            '1m': timedelta(minutes=1),
            '5m': timedelta(minutes=5),
            '15m': timedelta(minutes=15),
            '1h': timedelta(hours=1),
            '4h': timedelta(hours=4),
            '1d': timedelta(days=1),
            '1w': timedelta(weeks=1),
            '1month': timedelta(days=30)
        }
        return interval_map.get(interval, timedelta(hours=1))

    async def get_bitcoin_news(self, limit: int = 20) -> List[Dict]:
        """Get Bitcoin news from news collector"""
        return await self.news_collector.get_bitcoin_news(limit)

    async def get_market_data(self) -> Dict:
        """Get comprehensive market data using historical data + live price"""
        try:
            current_price = await self.price_collector.get_current_btc_price()
            historical_data = self.historical_collector.get_historical_data(days=7, interval="1d")
            
            if historical_data and len(historical_data) >= 2:
                prices = [d['close'] for d in historical_data]
                
                # Calculate changes
                price_change_24h = ((current_price - prices[-2]) / prices[-2]) * 100 if len(prices) >= 2 else 0
                price_change_7d = ((current_price - prices[0]) / prices[0]) * 100 if len(prices) >= 2 else 0
                
                volume_24h = historical_data[-1]['volume'] if historical_data else 0
                
                market_data = {
                    "current_price": current_price,
                    "price_change_24h": round(price_change_24h, 2),
                    "price_change_7d": round(price_change_7d, 2),
                    "volume_24h": volume_24h,
                    "market_cap": current_price * 19500000,
                    "high_24h": max(prices[-24:] + [current_price]) if len(prices) >= 24 else current_price * 1.02,
                    "low_24h": min(prices[-24:] + [current_price]) if len(prices) >= 24 else current_price * 0.98,
                    "all_time_high": 69000,
                    "all_time_low": 67,
                    "volatility": self.calculate_volatility(prices + [current_price])
                }
            else:
                # Fallback calculations
                market_data = {
                    "current_price": current_price,
                    "price_change_24h": 0.0,
                    "price_change_7d": 0.0,
                    "volume_24h": 0,
                    "market_cap": current_price * 19500000,
                    "high_24h": current_price * 1.02,
                    "low_24h": current_price * 0.98,
                    "all_time_high": 69000,
                    "all_time_low": 67,
                    "volatility": 0.02
                }
            
            print("✅ Market data collected successfully")
            return market_data
            
        except Exception as e:
            print(f"❌ Error getting market data: {e}")
            return {
                "current_price": 50000,
                "price_change_24h": 0,
                "price_change_7d": 0,
                "volume_24h": 0,
                "market_cap": 975000000000,
                "high_24h": 51000,
                "low_24h": 49000,
                "all_time_high": 69000,
                "all_time_low": 67,
                "volatility": 0.02
            }

    def calculate_volatility(self, prices: List[float], window: int = 24) -> float:
        """Calculate price volatility"""
        if len(prices) < window:
            return 0.02
        
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] > 0:
                returns.append((prices[i] - prices[i-1]) / prices[i-1])
        
        if not returns:
            return 0.02
            
        recent_returns = returns[-window:]
        volatility = np.std(recent_returns) * np.sqrt(365)
        return float(volatility)

    def get_csv_info(self) -> Dict:
        """Get information about the loaded CSV data"""
        return self.historical_collector.get_csv_info()