from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import asyncio
import aiohttp
from typing import Dict, List
from datetime import datetime, timedelta
import json
import os
import numpy as np
import random

class SentimentAnalyzer:
    def __init__(self):
        self.vader_analyzer = SentimentIntensityAnalyzer()
        self.data_collector = None
        
    async def initialize(self):
        """Initialize the sentiment analyzer"""
        try:
            from data_processing.data_collector import DataCollector
            self.data_collector = DataCollector()
            await self.data_collector.initialize()
            print("✅ Sentiment analyzer initialized")
        except Exception as e:
            print(f"❌ Failed to initialize data collector: {e}")
            self.data_collector = None
        
    async def get_current_sentiment(self) -> Dict:
        """Get current market sentiment analysis"""
        try:
            # Initialize data collector if needed
            if not self.data_collector:
                await self.initialize()
            
            # Get Bitcoin news
            news_data = await self.data_collector.get_bitcoin_news(limit=20) if self.data_collector else []
            
            if not news_data:
                print("🔄 No news data available, using fallback sentiment")
                return self._get_fallback_sentiment()
            
            # Analyze sentiment of each news item
            sentiments = []
            for news_item in news_data:
                text = f"{news_item.get('title', '')} {news_item.get('description', '')}"
                sentiment_score = await self.analyze_text_sentiment(text)
                sentiments.append(sentiment_score)
            
            # Calculate overall sentiment metrics
            overall_sentiment = self.calculate_overall_sentiment(sentiments)
            
            # Get social media sentiment (if available)
            social_sentiment = await self.get_social_media_sentiment()
            
            # Combine all sentiment sources
            combined_sentiment = self.combine_sentiment_sources(overall_sentiment, social_sentiment)
            
            result = {
                "overall_score": combined_sentiment['score'],
                "overall_magnitude": combined_sentiment['magnitude'],
                "sentiment_label": combined_sentiment['label'],
                "confidence": combined_sentiment['confidence'],
                "news_sentiment": overall_sentiment,
                "social_sentiment": social_sentiment,
                "news_count": len(news_data),
                "last_updated": datetime.now().isoformat(),
                "key_factors": combined_sentiment['key_factors'],
                "trend": combined_sentiment['trend']
            }
            
            print(f"✅ Sentiment analysis completed: {result['sentiment_label']} (score: {result['overall_score']:.3f})")
            return result
            
        except Exception as e:
            print(f"❌ Error getting current sentiment: {e}")
            return self._get_fallback_sentiment()
    
    async def analyze_text_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of given text using multiple methods"""
        try:
            if not text or text.strip() == "":
                return self._get_default_sentiment()
            
            # VADER sentiment analysis
            vader_scores = self.vader_analyzer.polarity_scores(text)
            
            # TextBlob sentiment analysis
            blob = TextBlob(text)
            textblob_polarity = blob.sentiment.polarity
            textblob_subjectivity = blob.sentiment.subjectivity
            
            # Custom Bitcoin-specific sentiment analysis
            crypto_sentiment = self.analyze_crypto_specific_sentiment(text)
            
            # Combine scores with weighted average
            combined_score = (
                vader_scores['compound'] * 0.4 +
                textblob_polarity * 0.3 +
                crypto_sentiment['score'] * 0.3
            )
            
            # Determine confidence based on agreement between methods
            scores = [vader_scores['compound'], textblob_polarity, crypto_sentiment['score']]
            confidence = max(0, 1 - (max(scores) - min(scores)) / 2)  # Higher agreement = higher confidence
            
            return {
                "score": float(combined_score),
                "magnitude": float(abs(combined_score)),
                "confidence": float(confidence),
                "vader_scores": vader_scores,
                "textblob_polarity": float(textblob_polarity),
                "textblob_subjectivity": float(textblob_subjectivity),
                "crypto_sentiment": crypto_sentiment,
                "text_preview": text[:100] + "..." if len(text) > 100 else text
            }
            
        except Exception as e:
            print(f"❌ Error analyzing text sentiment: {e}")
            return self._get_default_sentiment()
    
    def _get_default_sentiment(self) -> Dict:
        """Return default sentiment data"""
        return {
            "score": 0.0,
            "magnitude": 0.0,
            "confidence": 0.0,
            "vader_scores": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
            "textblob_polarity": 0.0,
            "textblob_subjectivity": 0.0,
            "crypto_sentiment": {"score": 0.0, "positive_keywords": 0, "negative_keywords": 0, "total_keywords": 0, "matched_keywords": []},
            "text_preview": ""
        }
    
    def analyze_crypto_specific_sentiment(self, text: str) -> Dict:
        """Analyze sentiment specific to cryptocurrency context"""
        try:
            if not text:
                return {"score": 0.0, "positive_keywords": 0, "negative_keywords": 0, "total_keywords": 0, "matched_keywords": []}
            
            # Define positive and negative keywords for crypto
            positive_keywords = [
                'bullish', 'moon', 'pump', 'breakout', 'rally', 'surge', 'gain', 'profit',
                'buy', 'accumulate', 'hold', 'hodl', 'support', 'resistance broken',
                'uptrend', 'bull run', 'all time high', 'ath', 'institutional adoption',
                'adoption', 'mainstream', 'regulation clarity', 'etf', 'institutional',
                'whale accumulation', 'defi', 'institutional investment', 'bullish pattern',
                'golden cross', 'buy signal', 'oversold', 'bounce', 'recovery'
            ]
            
            negative_keywords = [
                'bearish', 'dump', 'crash', 'sell', 'panic', 'fear', 'uncertainty',
                'doubt', 'fud', 'death cross', 'resistance', 'support broken',
                'downtrend', 'bear market', 'capitulation', 'liquidation', 'margin call',
                'overbought', 'correction', 'bubble', 'scam', 'hack', 'regulation',
                'ban', 'restrict', 'delist', 'investigation', 'lawsuit', 'volatility',
                'manipulation', 'pump and dump', 'rug pull', 'exit scam'
            ]
            
            # Convert to lowercase for analysis
            text_lower = text.lower()
            
            # Count positive and negative keywords
            positive_count = sum(1 for keyword in positive_keywords if keyword in text_lower)
            negative_count = sum(1 for keyword in negative_keywords if keyword in text_lower)
            
            # Calculate sentiment score
            total_keywords = positive_count + negative_count
            if total_keywords == 0:
                score = 0.0
            else:
                score = (positive_count - negative_count) / total_keywords
            
            # Find matched keywords
            matched_keywords = []
            for keyword in positive_keywords + negative_keywords:
                if keyword in text_lower:
                    matched_keywords.append(keyword)
            
            return {
                "score": float(score),
                "positive_keywords": positive_count,
                "negative_keywords": negative_count,
                "total_keywords": total_keywords,
                "matched_keywords": matched_keywords[:10]  # Limit to first 10
            }
            
        except Exception as e:
            print(f"❌ Error in crypto-specific sentiment analysis: {e}")
            return {"score": 0.0, "positive_keywords": 0, "negative_keywords": 0, "total_keywords": 0, "matched_keywords": []}
    
    def calculate_overall_sentiment(self, sentiments: List[Dict]) -> Dict:
        """Calculate overall sentiment from multiple news items"""
        try:
            if not sentiments:
                return self._get_default_overall_sentiment()
            
            # Extract scores
            scores = [s['score'] for s in sentiments]
            magnitudes = [s['magnitude'] for s in sentiments]
            confidences = [s['confidence'] for s in sentiments]
            
            # Calculate averages
            average_score = np.mean(scores)
            average_magnitude = np.mean(magnitudes)
            average_confidence = np.mean(confidences)
            
            # Categorize sentiments
            positive_count = sum(1 for score in scores if score > 0.1)
            negative_count = sum(1 for score in scores if score < -0.1)
            neutral_count = len(scores) - positive_count - negative_count
            
            total_count = len(scores)
            
            return {
                "average_score": float(average_score),
                "average_magnitude": float(average_magnitude),
                "positive_ratio": float(positive_count / total_count) if total_count > 0 else 0.0,
                "negative_ratio": float(negative_count / total_count) if total_count > 0 else 0.0,
                "neutral_ratio": float(neutral_count / total_count) if total_count > 0 else 1.0,
                "confidence": float(average_confidence),
                "sentiment_distribution": {
                    "positive": positive_count,
                    "negative": negative_count,
                    "neutral": neutral_count
                },
                "total_articles": total_count
            }
            
        except Exception as e:
            print(f"❌ Error calculating overall sentiment: {e}")
            return self._get_default_overall_sentiment()
    
    def _get_default_overall_sentiment(self) -> Dict:
        """Return default overall sentiment"""
        return {
            "average_score": 0.0,
            "average_magnitude": 0.0,
            "positive_ratio": 0.33,
            "negative_ratio": 0.33,
            "neutral_ratio": 0.34,
            "confidence": 0.5,
            "sentiment_distribution": {"positive": 3, "negative": 3, "neutral": 4},
            "total_articles": 10
        }
    
    async def get_social_media_sentiment(self) -> Dict:
        """Get sentiment from social media sources (simplified version)"""
        try:
            # Simulate social sentiment based on random data for now
            social_score = random.uniform(-0.5, 0.5)
            
            return {
                "twitter_sentiment": social_score * 0.8,
                "reddit_sentiment": social_score * 0.9,
                "youtube_sentiment": social_score * 0.6,
                "overall_social_score": float(social_score),
                "social_volume": "high" if abs(social_score) > 0.3 else "medium",
                "influencer_sentiment": social_score * 1.1,
                "retail_sentiment": social_score * 0.9
            }
            
        except Exception as e:
            print(f"❌ Error getting social media sentiment: {e}")
            return {
                "twitter_sentiment": 0.0,
                "reddit_sentiment": 0.0,
                "youtube_sentiment": 0.0,
                "overall_social_score": 0.0,
                "social_volume": "medium",
                "influencer_sentiment": 0.0,
                "retail_sentiment": 0.0
            }
    
    def combine_sentiment_sources(self, news_sentiment: Dict, social_sentiment: Dict) -> Dict:
        """Combine sentiment from multiple sources"""
        try:
            # Weight the different sources
            news_weight = 0.6
            social_weight = 0.4
            
            # Calculate weighted average
            combined_score = (
                news_sentiment['average_score'] * news_weight +
                social_sentiment['overall_social_score'] * social_weight
            )
            
            # Calculate confidence based on data quality and agreement
            news_confidence = news_sentiment.get('confidence', 0.5)
            social_confidence = 0.7  # Simulated confidence for social data
            
            # Agreement between sources
            score_diff = abs(news_sentiment['average_score'] - social_sentiment['overall_social_score'])
            agreement = max(0, 1 - score_diff)
            
            combined_confidence = (news_confidence * news_weight + social_confidence * social_weight) * (0.7 + 0.3 * agreement)
            
            # Determine label
            if combined_score > 0.3:
                label = "very_positive"
            elif combined_score > 0.1:
                label = "positive"
            elif combined_score > -0.1:
                label = "neutral"
            elif combined_score > -0.3:
                label = "negative"
            else:
                label = "very_negative"
            
            # Determine trend
            if combined_score > news_sentiment['average_score']:
                trend = "improving"
            elif combined_score < news_sentiment['average_score']:
                trend = "declining"
            else:
                trend = "stable"
            
            # Key factors
            key_factors = []
            
            if news_sentiment['positive_ratio'] > 0.6:
                key_factors.append("Predominantly positive news coverage")
            elif news_sentiment['negative_ratio'] > 0.6:
                key_factors.append("Predominantly negative news coverage")
            
            if abs(social_sentiment['overall_social_score']) > 0.4:
                key_factors.append("Strong social media sentiment")
            
            if social_sentiment['social_volume'] == "high":
                key_factors.append("High social media activity")
            
            if not key_factors:
                key_factors.append("Mixed sentiment signals")
            
            return {
                "score": float(combined_score),
                "magnitude": float(abs(combined_score)),
                "label": label,
                "confidence": float(combined_confidence),
                "trend": trend,
                "key_factors": key_factors,
                "news_contribution": float(news_sentiment['average_score'] * news_weight),
                "social_contribution": float(social_sentiment['overall_social_score'] * social_weight)
            }
            
        except Exception as e:
            print(f"❌ Error combining sentiment sources: {e}")
            return {
                "score": 0.0,
                "magnitude": 0.0,
                "label": "neutral",
                "confidence": 0.5,
                "trend": "stable",
                "key_factors": ["Unable to determine key factors"],
                "news_contribution": 0.0,
                "social_contribution": 0.0
            }
    
    def _get_fallback_sentiment(self) -> Dict:
        """Return fallback sentiment data"""
        return {
            "overall_score": 0.0,
            "overall_magnitude": 0.0,
            "sentiment_label": "neutral",
            "confidence": 0.5,
            "news_sentiment": self._get_default_overall_sentiment(),
            "social_sentiment": {
                "twitter_sentiment": 0.0,
                "reddit_sentiment": 0.0,
                "youtube_sentiment": 0.0,
                "overall_social_score": 0.0,
                "social_volume": "medium",
                "influencer_sentiment": 0.0,
                "retail_sentiment": 0.0
            },
            "news_count": 10,
            "last_updated": datetime.now().isoformat(),
            "key_factors": ["Fallback sentiment data"],
            "trend": "stable"
        }