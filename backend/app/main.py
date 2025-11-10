from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
import asyncio
from datetime import datetime, timedelta
import json
import os
from typing import Optional, List, Dict
import random
import traceback
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import custom modules
try:
    from ml.predictor import BitcoinPredictor
    from data_processing.data_collector import DataCollector
    from data_processing.technical_indicators import TechnicalIndicators
    from data_processing.sentiment_analyzer import SentimentAnalyzer
except ImportError as e:
    logger.warning(f"Optional module import failed: {e}")

app = FastAPI(title="Bitcoin Prediction API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception handler: {str(exc)}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "path": request.url.path
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP exception: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "Request failed",
            "message": exc.detail,
            "path": request.url.path
        }
    )

# Initialize components with error handling
try:
    predictor = BitcoinPredictor()
    data_collector = DataCollector()
    tech_indicators = TechnicalIndicators()
    sentiment_analyzer = SentimentAnalyzer()
    components_loaded = True
except Exception as e:
    logger.error(f"Failed to initialize components: {e}")
    components_loaded = False
    # Create mock components for fallback
    predictor = None
    data_collector = None
    tech_indicators = None
    sentiment_analyzer = None

# Pydantic models for request/response
class TradingParameters(BaseModel):
    lot_size: float
    entry_price: float
    account_balance: float
    risk_percentage: float = 2.0
    trading_style: str = "medium"

class PredictionRequest(BaseModel):
    timeframe: str = "1h"
    prediction_days: int = 7

class PredictionResponse(BaseModel):
    dates: List[str]
    predicted_prices: List[float]
    confidence: float
    trend: str
    support_levels: List[float]
    resistance_levels: List[float]

@app.on_event("startup")
async def startup_event():
    """Initialize the application and load models"""
    logger.info("Starting Bitcoin Prediction API...")
    
    if not components_loaded:
        logger.error("Components failed to load during initialization")
        return
    
    try:
        await predictor.load_models()
        logger.info("✅ Models loaded successfully")
    except Exception as e:
        logger.error(f"❌ Failed to load models: {e}")
    
    try:
        await data_collector.initialize()
        logger.info("✅ Data collector initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize data collector: {e}")
    
    logger.info("🚀 API ready!")

@app.get("/")
async def root():
    return {
        "message": "Bitcoin Prediction API", 
        "version": "1.0.0",
        "status": "healthy" if components_loaded else "degraded",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/current-price")
async def get_current_price():
    """Get current Bitcoin price"""
    if not components_loaded or not data_collector:
        return _fallback_current_price()
    
    try:
        current_price = await data_collector.get_current_btc_price()
        logger.info(f"✅ Current price fetched: ${current_price:,.2f}")
        return {
            "price": current_price, 
            "timestamp": datetime.now().isoformat(),
            "source": "live"
        }
    except Exception as e:
        logger.error(f"❌ Error fetching current price: {e}")
        return _fallback_current_price()

def _fallback_current_price():
    """Fallback current price data"""
    price = random.randint(45000, 55000)
    logger.info(f"🔄 Using fallback price: ${price:,.2f}")
    return {
        "price": price,
        "timestamp": datetime.now().isoformat(),
        "source": "fallback",
        "note": "Using simulated data"
    }

@app.get("/api/historical-data")
async def get_historical_data(days: int = 30):
    """Get historical Bitcoin price data"""
    if not components_loaded or not data_collector:
        return _fallback_historical_data(days)
    
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        data = await data_collector.get_historical_data(days=days)
        logger.info(f"✅ Historical data fetched: {len(data)} records")
        return {
            "data": data, 
            "count": len(data),
            "days": days,
            "source": "live"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching historical data: {e}")
        return _fallback_historical_data(days)

def _fallback_historical_data(days: int):
    """Fallback historical data"""
    data = []
    base_price = 50000
    
    for i in range(days):
        timestamp = datetime.now() - timedelta(days=days - i)
        price = base_price + random.randint(-2000, 2000)
        data.append({
            "timestamp": timestamp.isoformat(),
            "price": price,
            "volume": random.randint(20000000, 50000000)
        })
    
    logger.info(f"🔄 Using fallback historical data: {len(data)} records")
    return {
        "data": data,
        "count": len(data),
        "days": days,
        "source": "fallback",
        "note": "Using simulated data"
    }

@app.post("/api/predict", response_model=PredictionResponse)
async def predict_bitcoin(request: PredictionRequest):
    """Get Bitcoin price predictions"""
    if not components_loaded or not predictor:
        return _fallback_predictions(request)
    
    try:
        if request.prediction_days < 1 or request.prediction_days > 30:
            raise HTTPException(status_code=400, detail="Prediction days must be between 1 and 30")
        
        predictions = await predictor.predict(
            timeframe=request.timeframe,
            days=request.prediction_days
        )
        logger.info(f"✅ Predictions generated for {request.prediction_days} days")
        return predictions
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error generating predictions: {e}")
        return _fallback_predictions(request)

def _fallback_predictions(request: PredictionRequest):
    """Fallback prediction data"""
    base_price = random.randint(48000, 52000)
    dates = []
    predicted_prices = []
    
    for i in range(request.prediction_days):
        dates.append((datetime.now() + timedelta(days=i+1)).isoformat())
        predicted_prices.append(base_price + random.randint(-1000, 1000))
    
    logger.info(f"🔄 Using fallback predictions for {request.prediction_days} days")
    return {
        "dates": dates,
        "predicted_prices": predicted_prices,
        "confidence": random.uniform(0.6, 0.9),
        "trend": random.choice(["bullish", "bearish", "neutral"]),
        "support_levels": [base_price - 1000, base_price - 500],
        "resistance_levels": [base_price + 500, base_price + 1000],
        "source": "fallback"
    }

@app.post("/api/update-historical-data")
async def update_historical_data():
    """Update historical data with recent prices"""
    try:
        await data_collector.update_historical_data()
        return {"message": "Historical data updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/historical-stats")
async def get_historical_stats():
    """Get statistics about historical data"""
    try:
        if hasattr(data_collector, 'historical_data'):
            data = data_collector.historical_data or []
            if data:
                dates = [datetime.fromisoformat(item['timestamp'].replace('Z', '+00:00')) for item in data]
                return {
                    "total_records": len(data),
                    "date_range": {
                        "start": min(dates).isoformat(),
                        "end": max(dates).isoformat()
                    },
                    "days_covered": (max(dates) - min(dates)).days,
                    "data_source": "CSV + Live Updates"
                }
        return {"message": "No historical data loaded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))    

@app.post("/api/trading-calculator")
async def trading_calculator(parameters: TradingParameters):
    """Calculate optimal stop-loss and take-profit levels"""
    try:
        # Validate input
        if parameters.lot_size <= 0:
            raise HTTPException(status_code=400, detail="Lot size must be positive")
        if parameters.entry_price <= 0:
            raise HTTPException(status_code=400, detail="Entry price must be positive")
        if parameters.account_balance <= 0:
            raise HTTPException(status_code=400, detail="Account balance must be positive")
        if parameters.risk_percentage <= 0 or parameters.risk_percentage > 50:
            raise HTTPException(status_code=400, detail="Risk percentage must be between 0.1 and 50")
        if parameters.trading_style not in ["conservative", "medium", "aggressive"]:
            raise HTTPException(status_code=400, detail="Trading style must be conservative, medium, or aggressive")
        
        if not components_loaded:
            return _fallback_trading_calculator(parameters)
        
        # Get current market conditions with fallbacks
        try:
            current_price = await data_collector.get_current_btc_price()
        except:
            current_price = parameters.entry_price
            
        try:
            market_sentiment = await sentiment_analyzer.get_current_sentiment()
        except:
            market_sentiment = {"overall_score": 0, "sentiment": "neutral"}
            
        try:
            technical_data = await tech_indicators.get_current_indicators()
        except:
            technical_data = {}
        
        recommendations = await predictor.calculate_trading_levels(
            lot_size=parameters.lot_size,
            entry_price=parameters.entry_price,
            account_balance=parameters.account_balance,
            risk_percentage=parameters.risk_percentage,
            trading_style=parameters.trading_style,
            current_price=current_price,
            market_sentiment=market_sentiment,
            technical_data=technical_data
        )
        
        logger.info(f"✅ Trading calculator completed for {parameters.trading_style} style")
        return recommendations
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in trading calculator: {e}")
        return _fallback_trading_calculator(parameters)

def _fallback_trading_calculator(parameters: TradingParameters):
    """Fallback trading calculator"""
    risk_amount = parameters.account_balance * (parameters.risk_percentage / 100)
    
    # Adjust based on trading style
    multiplier = {
        "conservative": 0.03,
        "medium": 0.05,
        "aggressive": 0.08
    }.get(parameters.trading_style, 0.05)
    
    stop_loss = parameters.entry_price * (1 - multiplier)
    take_profit = parameters.entry_price * (1 + multiplier * 1.5)
    
    return {
        "entry_price": parameters.entry_price,
        "stop_loss": round(stop_loss, 2),
        "take_profit": round(take_profit, 2),
        "position_size": parameters.lot_size,
        "risk_amount": round(risk_amount, 2),
        "risk_reward_ratio": round(1.5, 2),
        "confidence": 0.7,
        "trend": "neutral",
        "recommendation": "Consider trade - moderate conditions",
        "source": "fallback"
    }

@app.get("/api/technical-indicators")
async def get_technical_indicators():
    """Get current technical indicators"""
    if not components_loaded or not tech_indicators:
        return _fallback_technical_indicators()
    
    try:
        indicators = await tech_indicators.get_current_indicators()
        logger.info("✅ Technical indicators fetched")
        return indicators
    except Exception as e:
        logger.error(f"❌ Error fetching technical indicators: {e}")
        return _fallback_technical_indicators()

def _fallback_technical_indicators():
    """Fallback technical indicators"""
    return {
        "rsi": random.uniform(30, 70),
        "macd": random.uniform(-100, 100),
        "macd_signal": random.uniform(-100, 100),
        "macd_histogram": random.uniform(-50, 50),
        "bollinger_upper": random.randint(52000, 56000),
        "bollinger_lower": random.randint(44000, 48000),
        "bollinger_middle": random.randint(48000, 52000),
        "moving_average_50": random.randint(48000, 52000),
        "moving_average_200": random.randint(46000, 50000),
        "volume": random.randint(20000000000, 40000000000),
        "volatility": random.uniform(0.01, 0.05),
        "source": "fallback"
    }

@app.get("/api/market-sentiment")
async def get_market_sentiment():
    """Get current market sentiment analysis"""
    if not components_loaded or not sentiment_analyzer:
        return _fallback_market_sentiment()
    
    try:
        sentiment = await sentiment_analyzer.get_current_sentiment()
        logger.info("✅ Market sentiment fetched")
        return sentiment
    except Exception as e:
        logger.error(f"❌ Error fetching market sentiment: {e}")
        return _fallback_market_sentiment()

def _fallback_market_sentiment():
    """Fallback market sentiment"""
    return {
        "overall_score": random.uniform(-1, 1),
        "bullish_percentage": random.randint(40, 80),
        "bearish_percentage": random.randint(20, 60),
        "neutral_percentage": random.randint(10, 30),
        "fear_greed_index": random.randint(20, 80),
        "sentiment": random.choice(["bullish", "bearish", "neutral"]),
        "last_updated": datetime.now().isoformat(),
        "source": "fallback"
    }

@app.get("/api/news")
async def get_bitcoin_news(limit: int = 10):
    """Get latest Bitcoin news"""
    if limit < 1 or limit > 50:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 50")
    
    if not components_loaded or not data_collector:
        return _fallback_news(limit)
    
    try:
        news = await data_collector.get_bitcoin_news(limit=limit)
        logger.info(f"✅ News fetched: {len(news)} articles")
        return {
            "news": news, 
            "count": len(news),
            "source": "live"
        }
    except Exception as e:
        logger.error(f"❌ Error fetching news: {e}")
        return _fallback_news(limit)

def _fallback_news(limit: int):
    """Fallback news data"""
    sample_news = [
        {
            "title": "Bitcoin Market Shows Resilience Amid Global Uncertainty",
            "description": "Cryptocurrency markets demonstrate strength despite macroeconomic challenges.",
            "url": "#",
            "published_at": datetime.now().isoformat(),
            "source": "Market News",
            "sentiment": "neutral"
        }
    ] * min(limit, 5)
    
    logger.info(f"🔄 Using fallback news: {len(sample_news)} articles")
    return {
        "news": sample_news[:limit],
        "count": len(sample_news[:limit]),
        "source": "fallback"
    }

@app.get("/api/model-performance")
async def get_model_performance():
    """Get model performance metrics"""
    if not components_loaded or not predictor:
        return _fallback_model_performance()
    
    try:
        performance = await predictor.get_performance_metrics()
        logger.info("✅ Model performance fetched")
        return performance
    except Exception as e:
        logger.error(f"❌ Error fetching model performance: {e}")
        return _fallback_model_performance()

def _fallback_model_performance():
    """Fallback model performance"""
    return {
        "lstm_accuracy": round(random.uniform(0.7, 0.9), 3),
        "ensemble_accuracy": round(random.uniform(0.8, 0.95), 3),
        "last_updated": datetime.now().isoformat(),
        "total_predictions": random.randint(1000, 5000),
        "successful_predictions": random.randint(800, 4500),
        "source": "fallback"
    }

@app.get("/api/market-data")
async def get_market_data():
    """Get comprehensive market data for dashboard"""
    try:
        if components_loaded and data_collector and hasattr(data_collector, 'get_market_data'):
            market_data = await data_collector.get_market_data()
            logger.info("✅ Market data fetched from collector")
            return {**market_data, "source": "live"}
        else:
            return _fallback_market_data()
    except Exception as e:
        logger.error(f"❌ Error fetching market data: {e}")
        return _fallback_market_data()

def _fallback_market_data():
    """Fallback market data"""
    current_price = random.randint(45000, 55000)
    logger.info("🔄 Using fallback market data")
    return {
        "current_price": current_price,
        "price_change_24h": round(random.uniform(-5, 5), 2),
        "price_change_7d": round(random.uniform(-10, 10), 2),
        "volume_24h": random.randint(20000000000, 40000000000),
        "market_cap": current_price * 19500000,
        "high_24h": current_price + random.randint(500, 2000),
        "low_24h": current_price - random.randint(500, 2000),
        "all_time_high": 69000,
        "all_time_low": 67,
        "volatility": round(random.uniform(0.01, 0.05), 4),
        "source": "fallback"
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if components_loaded else "degraded",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "components_loaded": components_loaded,
        "message": "All systems operational" if components_loaded else "Some components failed to load"
    }

@app.post("/api/retrain-model")
async def retrain_model(background_tasks: BackgroundTasks):
    """Trigger model retraining"""
    if not components_loaded or not predictor:
        raise HTTPException(status_code=503, detail="Predictor not available")
    
    try:
        background_tasks.add_task(predictor.retrain_models)
        logger.info("✅ Model retraining started")
        return {"message": "Model retraining started in background"}
    except Exception as e:
        logger.error(f"❌ Error starting model retraining: {e}")
        raise HTTPException(status_code=500, detail="Failed to start model retraining")

# Remove or fix static files mounting
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except:
    logger.warning("Static files directory not found, skipping...")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)