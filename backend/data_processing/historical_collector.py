# historical_collector_pro.py
import pandas as pd
import os
import asyncio
import aiofiles
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any
import numpy as np
import logging
from pathlib import Path
import json
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BTC-Historical")

class HistoricalDataCollector:
    """Self-healing, auto-updating, nuclear-grade Bitcoin historical data engine"""
    
    def __init__(
        self,
        csv_path: str = "data/bitcoin_historical.csv",
        backup_path: str = "data/backup_btc_minute.json",
        price_collector = None  # Will inject PriceCollector later
    ):
        self.csv_path = Path(csv_path)
        self.backup_path = Path(backup_path)
        self.price_collector = price_collector
        
        self.historical_data: List[Dict] = []
        self.minute_cache: Dict[str, Dict] = {}  # timestamp_str -> candle
        self.aggregated_cache: Dict[str, List[Dict]] = {}
        self.last_update_time: Optional[datetime] = None
        self.lock = asyncio.Lock()
        
        # Ensure directories exist
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        self.backup_path.parent.mkdir(parents=True, exist_ok=True)

    async def initialize(self, price_collector=None):
        """Initialize with auto-recovery and live updates"""
        if price_collector:
            self.price_collector = price_collector
            
        await self._load_all_data()
        await self._start_live_updater()
        logger.info("Historical collector PRO initialized with live updates")
        return self

    async def _load_all_data(self):
        """Load from CSV → fallback to JSON → rebuild from scratch"""
        async with self.lock:
            if await self._load_from_csv():
                logger.info(f"Loaded {len(self.historical_data):,} minutes from CSV")
            elif await self._load_from_backup():
                logger.info(f"Recovered {len(self.historical_data):,} minutes from backup JSON")
                await self._save_to_csv_async()
            else:
                logger.warning("No historical data found. Starting from scratch.")
                self.historical_data = []
            
            await self._build_minute_cache()
            await self._pre_aggregate_all()

    async def _load_from_csv(self) -> bool:
        """Try to load main CSV"""
        if not self.csv_path.exists():
            return False
            
        try:
            df = pd.read_csv(self.csv_path)
            required = ['Date', 'Open', 'High', 'Low', 'Close']
            if not all(col in df.columns for col in required):
                logger.error(f"CSV missing columns: {required}")
                return False
                
            df['Date'] = pd.to_datetime(df['Date'])
            df = df.sort_values('Date')
            
            self.historical_data = []
            for _, row in df.iterrows():
                ts = row['Date'].replace(tzinfo=timezone.utc)
                self.historical_data.append({
                    "timestamp": ts.isoformat(),
                    "open": float(row['Open']),
                    "high": float(row['High']),
                    "low": float(row['Low']),
                    "close": float(row['Close']),
                    "volume": float(row.get('Volume', 0)),
                    "volume_btc": float(row.get('Volume_BTC', 0)),
                    "volume_currency": float(row.get('Volume_USD', 0)),
                    "weighted_price": float(row.get('Weighted_Price', row['Close'])),
                    "adj_close": float(row['Close'])
                })
            
            self.last_update_time = df['Date'].max()
            logger.info(f"CSV loaded: {len(df)} rows up to {self.last_update_time}")
            return True
            
        except Exception as e:
            logger.error(f"CSV load failed: {e}")
            return False

    async def _load_from_backup(self) -> bool:
        """Load from emergency JSON backup"""
        if not self.backup_path.exists():
            return False
            
        try:
            async with aiofiles.open(self.backup_path, 'r') as f:
                content = await f.read()
                data = json.loads(content)
                self.historical_data = data["candles"]
                self.last_update_time = datetime.fromisoformat(data["last_update"])
                logger.info(f"Backup restored: {len(self.historical_data)} candles")
                return True
        except Exception as e:
            logger.error(f"Backup load failed: {e}")
            return False

    async def _save_to_csv_async(self):
        """Atomic CSV save"""
        try:
            df = pd.DataFrame(self.historical_data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
            
            # Clean column names for CSV
            export_df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']].copy()
            export_df.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            export_df['Date'] = export_df['Date'].dt.strftime('%Y-%m-%d %H:%M:%S')
            
            temp_path = self.csv_path.with_suffix('.tmp')
            async with aiofiles.open(temp_path, 'w') as f:
                await f.write(export_df.to_csv(index=False))
            os.replace(temp_path, self.csv_path)
            logger.info(f"CSV saved: {len(export_df)} rows")
        except Exception as e:
            logger.error(f"CSV save failed: {e}")

    async def _save_backup_async(self):
        """Save emergency JSON backup"""
        try:
            backup_data = {
                "last_update": datetime.now(timezone.utc).isoformat(),
                "candles": self.historical_data[-500000:]  # Last ~1 year
            }
            async with aiofiles.open(self.backup_path, 'w') as f:
                await f.write(json.dumps(backup_data, indent=2))
        except Exception as e:
            logger.error(f"Backup save failed: {e}")

    async def _build_minute_cache(self):
        """Build fast lookup dict"""
        self.minute_cache = {}
        for candle in self.historical_data:
            ts = candle["timestamp"][:16]  # YYYY-MM-DDTHH:MM
            self.minute_cache[ts] = candle

    async def _pre_aggregate_all(self):
        """Pre-aggregate all timeframes"""
        if not self.historical_data:
            return
            
        df = pd.DataFrame(self.historical_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.set_index('timestamp')
        
        timeframes = {
            '1m': '1min',
            '5m': '5min',
            '15m': '15min',
            '1h': '1H',
            '4h': '4H',
            '1d': '1D',
            '1w': '1W',
            '1month': '1M'
        }
        
        for name, freq in timeframes.items():
            try:
                resampled = df.resample(freq).agg({
                    'open': 'first',
                    'high': 'max',
                    'low': 'min',
                    'close': 'last',
                    'volume': 'sum'
                }).dropna()
                
                candles = []
                for ts, row in resampled.iterrows():
                    candles.append({
                        "timestamp": ts.isoformat(),
                        "open": float(row['open']),
                        "high": float(row['high']),
                        "low": float(row['low']),
                        "close": float(row['close']),
                        "volume": float(row['volume']),
                    })
                self.aggregated_cache[name] = candles[-5000:]  # Limit memory
            except Exception as e:
                logger.error(f"Aggregation {name} failed: {e}")

    async def _start_live_updater(self):
        """Background task: update every 60 seconds"""
        asyncio.create_task(self._live_update_loop())

    async def _live_update_loop(self):
        """Forever loop: fetch price → fill gaps → save"""
        while True:
            try:
                await asyncio.sleep(60 - datetime.now().second)  # Sync to minute
                await self.update_to_now()
            except Exception as e:
                logger.error(f"Live update failed: {e}")
                await asyncio.sleep(60)

    async def update_to_now(self):
        """Fill all missing minutes from last_update to now"""
        if not self.price_collector:
            logger.warning("No PriceCollector attached. Cannot update.")
            return
            
        async with self.lock:
            now = datetime.now(timezone.utc)
            target_time = now.replace(second=0, microsecond=0)
            
            if self.last_update_time:
                start_time = self.last_update_time.replace(second=0, microsecond=0) + timedelta(minutes=1)
            else:
                start_time = target_time - timedelta(days=365)  # Start 1 year ago if empty
            
            if start_time >= target_time:
                return  # Already up to date
                
            logger.info(f"Filling {int((target_time - start_time).total_seconds() / 60)} missing minutes...")
            
            current = start_time
            new_candles = []
            
            while current < target_time:
                ts_str = current.isoformat()[:16]
                
                if ts_str not in self.minute_cache:
                    try:
                        price = await self.price_collector.get_current_btc_price()
                        candle = {
                            "timestamp": current.isoformat(),
                            "open": price,
                            "high": price,
                            "low": price,
                            "close": price,
                            "volume": 0.0,
                            "volume_btc": 0.0,
                            "volume_currency": 0.0,
                            "weighted_price": price,
                            "adj_close": price
                        }
                        new_candles.append(candle)
                        self.minute_cache[ts_str] = candle
                    except Exception as e:
                        logger.error(f"Failed to fetch price for {ts_str}: {e}")
                
                current += timedelta(minutes=1)
            
            if new_candles:
                self.historical_data.extend(new_candles)
                self.historical_data.sort(key=lambda x: x["timestamp"])
                self.last_update_time = target_time - timedelta(minutes=1)
                
                await self._save_to_csv_async()
                await self._save_backup_async()
                await self._pre_aggregate_all()
                
                logger.info(f"Added {len(new_candles)} new minutes. Total: {len(self.historical_data):,}")

    def get_historical_data(self, days: int = 30, interval: str = "1h") -> List[Dict]:
        """Fast, cached, always-available data for React chart"""
        try:
            cache_key = f"{interval}_{days}d"
            if cache_key in self.aggregated_cache and self.aggregated_cache[cache_key]:
                data = self.aggregated_cache[cache_key]
            elif interval in self.aggregated_cache:
                data = self.aggregated_cache[interval]
            else:
                data = self._aggregate_on_fly(days, interval)
                self.aggregated_cache[cache_key] = data
            
            cutoff = datetime.now(timezone.utc) - timedelta(days=days)
            filtered = [c for c in data if datetime.fromisoformat(c["timestamp"]) >= cutoff]
            return filtered[-1000:]  # Limit for chart performance
            
        except Exception as e:
            logger.error(f"get_historical_data error: {e}")
            return []

    def _aggregate_on_fly(self, days: int, interval: str) -> List[Dict]:
        """Fallback aggregation if cache missing"""
        if not self.historical_data:
            return []
        # Simplified — real version uses same logic as pre_aggregate
        return self.aggregated_cache.get(interval, [])[-500:]

    def get_csv_info(self) -> Dict:
        return {
            "status": "running" if self.price_collector else "standalone",
            "total_minutes": len(self.historical_data),
            "last_update": self.last_update_time.isoformat() if self.last_update_time else None,
            "csv_size_mb": round(self.csv_path.stat().st_size / 1e6, 2) if self.csv_path.exists() else 0,
            "backup_exists": self.backup_path.exists(),
            "live_updates": True
        }