import React, { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import axios from 'axios'
import PriceChart from '../components/PriceChart'
import PredictionOverlay from '../components/PredictionOverlay'
import MarketStats from '../components/MarketStats'
import TechnicalIndicators from '../components/TechnicalIndicators'
import NewsFeed from '../components/NewsFeed'
import SentimentGauge from '../components/SentimentGauge'
import LoadingSpinner from '../components/LoadingSpinner'
import './Dashboard.css'

const Dashboard = () => {
  const [selectedTimeframe, setSelectedTimeframe] = useState('1h')
  const [showPredictions, setShowPredictions] = useState(true)

  // Fetch market data
  const { data: marketData, isLoading: marketLoading } = useQuery(
    'marketData',
    async () => {
      const response = await axios.get('/api/market-data')
      return response.data
    },
    {
      refetchInterval: 60000, // Refetch every minute
    }
  )

  // Fetch technical indicators
  const { data: technicalData, isLoading: technicalLoading } = useQuery(
    'technicalIndicators',
    async () => {
      const response = await axios.get('/api/technical-indicators')
      return response.data
    },
    {
      refetchInterval: 300000, // Refetch every 5 minutes
    }
  )

  // Fetch predictions
  const { data: predictions, isLoading: predictionsLoading } = useQuery(
    'predictions',
    async () => {
      const response = await axios.post('/api/predict', {
        timeframe: selectedTimeframe,
        prediction_days: 7
      })
      return response.data
    },
    {
      enabled: showPredictions,
      refetchInterval: 900000, // Refetch every 15 minutes
    }
  )

  // Fetch news
  const { data: newsData, isLoading: newsLoading } = useQuery(
    'news',
    async () => {
      const response = await axios.get('/api/news?limit=5')
      return response.data
    },
    {
      refetchInterval: 600000, // Refetch every 10 minutes
    }
  )

  // Fetch sentiment
  const { data: sentimentData, isLoading: sentimentLoading } = useQuery(
    'sentiment',
    async () => {
      const response = await axios.get('/api/market-sentiment')
      return response.data
    },
    {
      refetchInterval: 300000, // Refetch every 5 minutes
    }
  )

  if (marketLoading || technicalLoading) {
    return <LoadingSpinner />
  }

  return (
    <div className="dashboard p-6 space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Bitcoin Dashboard</h1>
          <p className="text-gray-400">Real-time analysis and AI-powered predictions</p>
        </div>
        
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <label className="text-sm text-gray-400">Timeframe:</label>
            <select
              value={selectedTimeframe}
              onChange={(e) => setSelectedTimeframe(e.target.value)}
              className="bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white text-sm"
            >
              <option value="1m">1 Minute</option>
              <option value="5m">5 Minutes</option>
              <option value="15m">15 Minutes</option>
              <option value="1h">1 Hour</option>
              <option value="4h">4 Hours</option>
              <option value="1d">1 Day</option>
            </select>
          </div>
          
          <button
            onClick={() => setShowPredictions(!showPredictions)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${showPredictions ? 'bg-blue-600 text-white' : 'bg-gray-700 text-gray-300'}`}
          >
            {showPredictions ? 'Hide Predictions' : 'Show Predictions'}
          </button>
        </div>
      </div>

      {/* Top Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <MarketStats data={marketData} />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Chart and Predictions */}
        <div className="lg:col-span-2 space-y-6">
          {/* Price Chart */}
          <div className="chart-container animate-fadeIn">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold text-white">Bitcoin Price Chart</h2>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                <span className="text-sm text-gray-400">Historical</span>
                {showPredictions && (
                  <>
                    <div className="w-3 h-3 bg-orange-500 rounded-full ml-4"></div>
                    <span className="text-sm text-gray-400">AI Prediction</span>
                  </>
                )}
              </div>
            </div>
            <PriceChart
              timeframe={selectedTimeframe}
              showPredictions={showPredictions}
              predictions={predictions}
              isLoading={predictionsLoading}
            />
            {showPredictions && predictions && (
              <PredictionOverlay predictions={predictions} />
            )}
          </div>

          {/* Technical Indicators */}
          <div className="chart-container animate-fadeIn">
            <h2 className="text-xl font-semibold text-white mb-4">Technical Indicators</h2>
            <TechnicalIndicators data={technicalData} isLoading={technicalLoading} />
          </div>
        </div>

        {/* Right Column - Sentiment and News */}
        <div className="space-y-6">
          {/* Sentiment Gauge */}
          <div className="chart-container animate-fadeIn">
            <h2 className="text-xl font-semibold text-white mb-4">Market Sentiment</h2>
            <SentimentGauge data={sentimentData} isLoading={sentimentLoading} />
          </div>

          {/* News Feed */}
          <div className="chart-container animate-fadeIn">
            <h2 className="text-xl font-semibold text-white mb-4">Latest News</h2>
            <NewsFeed data={newsData} isLoading={newsLoading} />
          </div>
        </div>
      </div>

      {/* Bottom Row - Additional Analysis */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Model Performance */}
        <div className="chart-container animate-fadeIn">
          <h2 className="text-xl font-semibold text-white mb-4">AI Model Performance</h2>
          <ModelPerformance />
        </div>

        {/* Market Overview */}
        <div className="chart-container animate-fadeIn">
          <h2 className="text-xl font-semibold text-white mb-4">Market Overview</h2>
          <MarketOverview data={marketData} />
        </div>
      </div>
    </div>
  )
}

// Model Performance Component
const ModelPerformance = () => {
  const { data: performanceData, isLoading } = useQuery(
    'modelPerformance',
    async () => {
      const response = await axios.get('/api/model-performance')
      return response.data
    }
  )

  if (isLoading) return <LoadingSpinner size="small" />

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-800 p-4 rounded-lg">
          <div className="text-sm text-gray-400">LSTM Accuracy</div>
          <div className="text-2xl font-bold text-blue-400">
            {((performanceData?.lstm_accuracy || 0) * 100).toFixed(1)}%
          </div>
        </div>
        <div className="bg-gray-800 p-4 rounded-lg">
          <div className="text-sm text-gray-400">Ensemble Accuracy</div>
          <div className="text-2xl font-bold text-green-400">
            {((performanceData?.ensemble_accuracy || 0) * 100).toFixed(1)}%
          </div>
        </div>
      </div>
      <div className="text-sm text-gray-400">
        Last updated: {new Date(performanceData?.last_updated || Date.now()).toLocaleString()}
      </div>
    </div>
  )
}

// Market Overview Component
const MarketOverview = ({ data }) => {
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-800 p-4 rounded-lg">
          <div className="text-sm text-gray-400">24h Change</div>
          <div className={`text-2xl font-bold ${(data?.price_change_24h || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {(data?.price_change_24h || 0).toFixed(2)}%
          </div>
        </div>
        <div className="bg-gray-800 p-4 rounded-lg">
          <div className="text-sm text-gray-400">7d Change</div>
          <div className={`text-2xl font-bold ${(data?.price_change_7d || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {(data?.price_change_7d || 0).toFixed(2)}%
          </div>
        </div>
      </div>
      <div className="bg-gray-800 p-4 rounded-lg">
        <div className="text-sm text-gray-400">Market Cap</div>
        <div className="text-xl font-bold text-white">
          ${(data?.market_cap / 1e9 || 0).toFixed(1)}B
        </div>
      </div>
    </div>
  )
}

export default Dashboard