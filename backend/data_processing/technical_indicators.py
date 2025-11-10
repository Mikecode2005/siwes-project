import pandas as pd
import numpy as np
from typing import Dict, List
import ta
from datetime import datetime
import asyncio

class TechnicalIndicators:
    def __init__(self):
        self.indicators_cache = {}
        
    async def get_current_indicators(self) -> Dict:
        """Get current technical indicators for Bitcoin"""
        try:
            from data_processing.data_collector import DataCollector
            collector = DataCollector()
            data = await collector.get_historical_data(days=30, interval="1h")
            
            if not data:
                return self._get_fallback_indicators()
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.set_index('timestamp')
            df = df.sort_index()
            
            # Calculate all technical indicators
            indicators = {}
            
            # Price-based indicators
            indicators.update(self.calculate_price_indicators(df))
            
            # Momentum indicators
            indicators.update(self.calculate_momentum_indicators(df))
            
            # Volatility indicators
            indicators.update(self.calculate_volatility_indicators(df))
            
            # Volume indicators
            indicators.update(self.calculate_volume_indicators(df))
            
            # Trend indicators
            indicators.update(self.calculate_trend_indicators(df))
            
            # Support and resistance levels
            indicators.update(self.calculate_support_resistance(df))
            
            # Market structure
            indicators.update(self.calculate_market_structure(df))
            
            return indicators
            
        except Exception as e:
            print(f"Error calculating technical indicators: {e}")
            return self._get_fallback_indicators()
    
    def calculate_price_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate price-based indicators"""
        indicators = {}
        
        # Moving averages
        periods = [5, 10, 20, 50, 100, 200]
        for period in periods:
            if len(df) >= period:
                indicators[f'ma_{period}'] = float(df['close'].rolling(window=period).mean().iloc[-1])
                indicators[f'ema_{period}'] = float(ta.trend.ema_indicator(df['close'], window=period).iloc[-1])
        
        # Price position relative to moving averages
        current_price = df['close'].iloc[-1]
        if 'ma_20' in indicators:
            indicators['price_vs_ma20'] = float((current_price - indicators['ma_20']) / indicators['ma_20'] * 100)
        
        # Golden cross / Death cross
        if len(df) >= 50:
            sma_50 = df['close'].rolling(window=50).mean()
            sma_200 = df['close'].rolling(window=200).mean()
            
            if len(sma_50.dropna()) > 0 and len(sma_200.dropna()) > 0:
                indicators['golden_cross_signal'] = float(sma_50.iloc[-1] - sma_200.iloc[-1])
                indicators['golden_cross_distance'] = float(abs(indicators['golden_cross_signal']) / sma_200.iloc[-1] * 100)
        
        return indicators
    
    def calculate_momentum_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate momentum indicators"""
        indicators = {}
        
        # RSI
        if len(df) >= 14:
            rsi = ta.momentum.RSIIndicator(df['close'], window=14)
            indicators['rsi'] = float(rsi.rsi().iloc[-1])
            
            # RSI interpretation
            rsi_value = indicators['rsi']
            if rsi_value > 70:
                indicators['rsi_signal'] = "overbought"
            elif rsi_value < 30:
                indicators['rsi_signal'] = "oversold"
            else:
                indicators['rsi_signal'] = "neutral"
        
        # MACD
        if len(df) >= 26:
            macd = ta.trend.MACD(df['close'])
            indicators['macd'] = float(macd.macd().iloc[-1])
            indicators['macd_signal'] = float(macd.macd_signal().iloc[-1])
            indicators['macd_histogram'] = float(macd.macd_diff().iloc[-1])
            
            # MACD interpretation
            if indicators['macd'] > indicators['macd_signal']:
                indicators['macd_trend'] = "bullish"
            else:
                indicators['macd_trend'] = "bearish"
        
        # Stochastic RSI
        if len(df) >= 14:
            stoch_rsi = ta.momentum.StochRSIIndicator(df['close'], window=14)
            indicators['stoch_rsi_k'] = float(stoch_rsi.stochrsi_k().iloc[-1])
            indicators['stoch_rsi_d'] = float(stoch_rsi.stochrsi_d().iloc[-1])
        
        # Williams %R
        if len(df) >= 14:
            williams_r = ta.momentum.WilliamsRIndicator(
                high=df['high'], 
                low=df['low'], 
                close=df['close'], 
                lbp=14
            )
            indicators['williams_r'] = float(williams_r.williams_r().iloc[-1])
        
        # MFI (Money Flow Index)
        if len(df) >= 14:
            mfi = ta.volume.MFIIndicator(
                high=df['high'], 
                low=df['low'], 
                close=df['close'], 
                volume=df['volume']
            )
            indicators['mfi'] = float(mfi.money_flow_index().iloc[-1])
        
        return indicators
    
    def calculate_volatility_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate volatility indicators"""
        indicators = {}
        
        # Bollinger Bands
        if len(df) >= 20:
            bb = ta.volatility.BollingerBands(df['close'], window=20)
            indicators['bb_upper'] = float(bb.bollinger_hband().iloc[-1])
            indicators['bb_lower'] = float(bb.bollinger_lband().iloc[-1])
            indicators['bb_middle'] = float(bb.bollinger_mavg().iloc[-1])
            indicators['bb_width'] = float(bb.bollinger_wband().iloc[-1])
            indicators['bb_position'] = float((df['close'].iloc[-1] - indicators['bb_lower']) / indicators['bb_width'])
        
        # Average True Range (ATR)
        if len(df) >= 14:
            atr = ta.volatility.AverageTrueRange(
                high=df['high'], 
                low=df['low'], 
                close=df['close'], 
                window=14
            )
            indicators['atr'] = float(atr.average_true_range().iloc[-1])
            indicators['atr_percentage'] = float(indicators['atr'] / df['close'].iloc[-1] * 100)
        
        # Keltner Channel
        if len(df) >= 20:
            kc = ta.volatility.KeltnerChannel(
                high=df['high'], 
                low=df['low'], 
                close=df['close'], 
                window=20
            )
            indicators['kc_upper'] = float(kc.keltner_channel_hband().iloc[-1])
            indicators['kc_lower'] = float(kc.keltner_channel_lband().iloc[-1])
            indicators['kc_middle'] = float(kc.keltner_channel_mband().iloc[-1])
        
        # Historical volatility
        if len(df) >= 30:
            returns = df['close'].pct_change()
            indicators['volatility_30d'] = float(returns.rolling(window=30).std().iloc[-1] * np.sqrt(365) * 100)
            indicators['volatility_7d'] = float(returns.rolling(window=7).std().iloc[-1] * np.sqrt(365) * 100)
        
        return indicators
    
    def calculate_volume_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate volume-based indicators"""
        indicators = {}
        
        # Volume moving averages
        periods = [5, 10, 20, 50]
        for period in periods:
            if len(df) >= period:
                indicators[f'volume_ma_{period}'] = float(df['volume'].rolling(window=period).mean().iloc[-1])
        
        # Volume ratio
        current_volume = df['volume'].iloc[-1]
        if 'volume_ma_20' in indicators:
            indicators['volume_ratio'] = float(current_volume / indicators['volume_ma_20'])
        
        # On-Balance Volume (OBV)
        obv = ta.volume.OnBalanceVolumeIndicator(close=df['close'], volume=df['volume'])
        indicators['obv'] = float(obv.on_balance_volume().iloc[-1])
        
        # Chaikin Money Flow
        if len(df) >= 20:
            cmf = ta.volume.ChaikinMoneyFlowIndicator(
                high=df['high'], 
                low=df['low'], 
                close=df['close'], 
                volume=df['volume'], 
                window=20
            )
            indicators['cmf'] = float(cmf.chaikin_money_flow().iloc[-1])
        
        # Volume-price trend
        vpt = ta.volume.VolumePriceTrendIndicator(close=df['close'], volume=df['volume'])
        indicators['vpt'] = float(vpt.volume_price_trend().iloc[-1])
        
        return indicators
    
    def calculate_trend_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate trend indicators"""
        indicators = {}
        
        # ADX (Average Directional Index)
        if len(df) >= 14:
            adx = ta.trend.ADXIndicator(
                high=df['high'], 
                low=df['low'], 
                close=df['close'], 
                window=14
            )
            indicators['adx'] = float(adx.adx().iloc[-1])
            
            # ADX interpretation
            adx_value = indicators['adx']
            if adx_value > 25:
                indicators['trend_strength'] = "strong"
            elif adx_value > 20:
                indicators['trend_strength'] = "moderate"
            else:
                indicators['trend_strength'] = "weak"
        
        # Parabolic SAR
        if len(df) >= 2:
            psar = ta.trend.PSARIndicator(
                high=df['high'], 
                low=df['low'], 
                close=df['close']
            )
            indicators['psar'] = float(psar.psar().iloc[-1])
            indicators['psar_up'] = float(psar.psar_up().iloc[-1]) if psar.psar_up().iloc[-1] else 0
            indicators['psar_down'] = float(psar.psar_down().iloc[-1]) if psar.psar_down().iloc[-1] else 0
        
        # Ichimoku Cloud (simplified)
        if len(df) >= 52:
            ichimoku = ta.trend.IchimokuIndicator(
                high=df['high'], 
                low=df['low'], 
                window1=9, 
                window2=26, 
                window3=52
            )
            indicators['ichimoku_a'] = float(ichimoku.ichimoku_a().iloc[-1])
            indicators['ichimoku_b'] = float(ichimoku.ichimoku_b().iloc[-1])
            indicators['ichimoku_base_line'] = float(ichimoku.ichimoku_base_line().iloc[-1])
            indicators['ichimoku_conversion_line'] = float(ichimoku.ichimoku_conversion_line().iloc[-1])
        
        # Moving Average Convergence/Divergence (MACD) already calculated
        
        return indicators
    
    def calculate_support_resistance(self, df: pd.DataFrame) -> Dict:
        """Calculate support and resistance levels"""
        indicators = {}
        
        # Pivot points
        pivot = (df['high'].iloc[-1] + df['low'].iloc[-1] + df['close'].iloc[-1]) / 3
        indicators['pivot_point'] = float(pivot)
        
        # Support levels
        indicators['support_s1'] = float(2 * pivot - df['high'].iloc[-1])
        indicators['support_s2'] = float(pivot - (df['high'].iloc[-1] - df['low'].iloc[-1]))
        indicators['support_s3'] = float(df['low'].iloc[-1] - 2 * (df['high'].iloc[-1] - pivot))
        
        # Resistance levels
        indicators['resistance_r1'] = float(2 * pivot - df['low'].iloc[-1])
        indicators['resistance_r2'] = float(pivot + (df['high'].iloc[-1] - df['low'].iloc[-1]))
        indicators['resistance_r3'] = float(df['high'].iloc[-1] + 2 * (pivot - df['low'].iloc[-1]))
        
        # Dynamic support/resistance based on recent data
        recent_data = df.tail(50)
        high_prices = recent_data['high'].values
        low_prices = recent_data['low'].values
        
        # Find local maxima and minima
        resistance_levels = []
        support_levels = []
        
        for i in range(2, len(high_prices) - 2):
            # Local maxima (resistance)
            if high_prices[i] > high_prices[i-1] and high_prices[i] > high_prices[i+1]:
                resistance_levels.append(high_prices[i])
            
            # Local minima (support)
            if low_prices[i] < low_prices[i-1] and low_prices[i] < low_prices[i+1]:
                support_levels.append(low_prices[i])
        
        # Sort and remove duplicates
        resistance_levels = sorted(list(set(resistance_levels)), reverse=True)[:3]
        support_levels = sorted(list(set(support_levels)))[:3]
        
        indicators['dynamic_resistance_levels'] = [float(x) for x in resistance_levels]
        indicators['dynamic_support_levels'] = [float(x) for x in support_levels]
        
        return indicators
    
    def calculate_market_structure(self, df: pd.DataFrame) -> Dict:
        """Calculate market structure indicators"""
        indicators = {}
        
        # Price structure
        current_price = df['close'].iloc[-1]
        price_change = ((current_price - df['close'].iloc[-2]) / df['close'].iloc[-2]) * 100
        
        # Market phase
        if len(df) >= 20:
            recent_high = df['high'].tail(20).max()
            recent_low = df['low'].tail(20).min()
            
            price_range = (recent_high - recent_low) / recent_low * 100
            
            if price_range < 5:
                indicators['market_phase'] = "consolidation"
            elif current_price > recent_high * 0.9:
                indicators['market_phase'] = "uptrend"
            elif current_price < recent_low * 1.1:
                indicators['market_phase'] = "downtrend"
            else:
                indicators['market_phase'] = "mixed"
        
        # Breakout detection
        if len(df) >= 20:
            bb_upper = ta.volatility.BollingerBands(df['close'], window=20).bollinger_hband().iloc[-1]
            bb_lower = ta.volatility.BollingerBands(df['close'], window=20).bollinger_lband().iloc[-1]
            
            if current_price > bb_upper:
                indicators['breakout_signal'] = "bullish_breakout"
            elif current_price < bb_lower:
                indicators['breakout_signal'] = "bearish_breakout"
            else:
                indicators['breakout_signal'] = "no_breakout"
        
        # Market momentum
        momentum_3d = ((current_price - df['close'].iloc[-72]) / df['close'].iloc[-72]) * 100 if len(df) >= 72 else 0
        momentum_7d = ((current_price - df['close'].iloc[-168]) / df['close'].iloc[-168]) * 100 if len(df) >= 168 else 0
        
        indicators['momentum_3d'] = float(momentum_3d)
        indicators['momentum_7d'] = float(momentum_7d)
        
        return indicators
    
    def _get_fallback_indicators(self) -> Dict:
        """Return fallback indicators when data is unavailable"""
        return {
            "ma_7": 50000.0,
            "ma_14": 49500.0,
            "ma_20": 49000.0,
            "ma_50": 48500.0,
            "ema_7": 50200.0,
            "ema_14": 49700.0,
            "rsi": 55.0,
            "rsi_signal": "neutral",
            "macd": 100.0,
            "macd_signal": 50.0,
            "macd_histogram": 50.0,
            "macd_trend": "bullish",
            "bb_upper": 52000.0,
            "bb_lower": 48000.0,
            "bb_middle": 50000.0,
            "bb_width": 4000.0,
            "bb_position": 0.5,
            "atr": 2000.0,
            "atr_percentage": 4.0,
            "volume_ma_20": 1000000.0,
            "volume_ratio": 1.0,
            "adx": 25.0,
            "trend_strength": "moderate",
            "pivot_point": 50000.0,
            "support_s1": 49000.0,
            "support_s2": 48000.0,
            "support_s3": 47000.0,
            "resistance_r1": 51000.0,
            "resistance_r2": 52000.0,
            "resistance_r3": 53000.0,
            "dynamic_support_levels": [48500.0, 48000.0, 47500.0],
            "dynamic_resistance_levels": [51500.0, 52000.0, 52500.0],
            "market_phase": "consolidation",
            "breakout_signal": "no_breakout",
            "momentum_3d": 2.0,
            "momentum_7d": 5.0
        }