import React, { useState } from 'react'
import { useQuery } from 'react-query'
import axios from 'axios'
import { FaCalculator, FaBitcoin, FaDollarSign, FaPercentage } from 'react-icons/fa'
import LoadingSpinner from '../components/LoadingSpinner'
import './TradingCalculator.css'

const TradingCalculator = () => {
  const [formData, setFormData] = useState({
    lot_size: 1,
    entry_price: 50000,
    account_balance: 10000,
    risk_percentage: 2,
    trading_style: 'medium'
  })

  const [calculated, setCalculated] = useState(null)
  const [isCalculating, setIsCalculating] = useState(false)

  // Fetch current BTC price
  const { data: currentPrice } = useQuery(
    'currentPrice',
    async () => {
      const response = await axios.get('/api/current-price')
      return response.data
    },
    {
      refetchInterval: 30000,
    }
  )

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: parseFloat(value) || 0
    }))
  }

  const handleStyleChange = (style) => {
    setFormData(prev => ({
      ...prev,
      trading_style: style
    }))
  }

  const calculateTradingLevels = async () => {
    setIsCalculating(true)
    try {
      const response = await axios.post('/api/trading-calculator', formData)
      setCalculated(response.data)
    } catch (error) {
      console.error('Error calculating trading levels:', error)
    } finally {
      setIsCalculating(false)
    }
  }

  const getRecommendationColor = (recommendation) => {
    if (recommendation?.includes('Strong')) return 'text-green-400'
    if (recommendation?.includes('Consider')) return 'text-yellow-400'
    if (recommendation?.includes('Avoid')) return 'text-red-400'
    return 'text-gray-400'
  }

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-400'
    if (confidence >= 0.6) return 'text-yellow-400'
    return 'text-red-400'
  }

  return (
    <div className="trading-calculator p-6">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Trading Calculator</h1>
          <p className="text-gray-400">AI-powered risk analysis and position sizing</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Input Form */}
          <div className="lg:col-span-1">
            <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
              <div className="flex items-center mb-6">
                <FaCalculator className="text-blue-400 text-xl mr-3" />
                <h2 className="text-xl font-semibold text-white">Trading Parameters</h2>
              </div>

              <form onSubmit={(e) => e.preventDefault()} className="space-y-4">
                {/* Lot Size */}
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    <FaBitcoin className="inline mr-2" />
                    Lot Size (BTC)
                  </label>
                  <input
                    type="number"
                    name="lot_size"
                    value={formData.lot_size}
                    onChange={handleInputChange}
                    min="0.001"
                    step="0.001"
                    className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white"
                  />
                </div>

                {/* Entry Price */}
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    <FaDollarSign className="inline mr-2" />
                    Entry Price (USD)
                  </label>
                  <div className="relative">
                    <input
                      type="number"
                      name="entry_price"
                      value={formData.entry_price}
                      onChange={handleInputChange}
                      min="0"
                      step="0.01"
                      className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white"
                    />
                    {currentPrice?.price && (
                      <button
                        type="button"
                        onClick={() => setFormData(prev => ({ ...prev, entry_price: currentPrice.price }))}
                        className="absolute right-2 top-2 text-xs text-blue-400 hover:text-blue-300"
                      >
                        Use Current
                      </button>
                    )}
                  </div>
                </div>

                {/* Account Balance */}
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    <FaDollarSign className="inline mr-2" />
                    Account Balance (USD)
                  </label>
                  <input
                    type="number"
                    name="account_balance"
                    value={formData.account_balance}
                    onChange={handleInputChange}
                    min="0"
                    step="100"
                    className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white"
                  />
                </div>

                {/* Risk Percentage */}
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    <FaPercentage className="inline mr-2" />
                    Risk Percentage (%)
                  </label>
                  <input
                    type="number"
                    name="risk_percentage"
                    value={formData.risk_percentage}
                    onChange={handleInputChange}
                    min="0.1"
                    max="10"
                    step="0.1"
                    className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white"
                  />
                </div>

                {/* Trading Style */}
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Trading Style
                  </label>
                  <div className="grid grid-cols-3 gap-2">
                    {['conservative', 'medium', 'aggressive'].map((style) => (
                      <button
                        key={style}
                        type="button"
                        onClick={() => handleStyleChange(style)}
                        className={`px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                          formData.trading_style === style
                            ? 'bg-blue-600 text-white'
                            : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                        }`}
                      >
                        {style.charAt(0).toUpperCase() + style.slice(1)}
                      </button>
                    ))}
                  </div>
                </div>

                <button
                  type="button"
                  onClick={calculateTradingLevels}
                  disabled={isCalculating}
                  className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white font-medium py-3 rounded-lg transition-colors"
                >
                  {isCalculating ? (
                    <div className="flex items-center justify-center">
                      <LoadingSpinner size="small" text="Calculating..." />
                    </div>
                  ) : (
                    'Calculate Trading Levels'
                  )}
                </button>
              </form>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-2">
            {calculated ? (
              <div className="space-y-6">
                {/* Trading Levels */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                  <h3 className="text-xl font-semibold text-white mb-4">Trading Levels</h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="bg-red-900/30 border border-red-700 rounded-lg p-4">
                      <div className="text-red-400 text-sm mb-1">Stop Loss</div>
                      <div className="text-2xl font-bold text-red-400">
                        ${calculated.stop_loss.toLocaleString()}
                      </div>
                      <div className="text-xs text-gray-400">
                        Risk: ${((calculated.entry_price - calculated.stop_loss) * calculated.lot_size).toLocaleString()}
                      </div>
                    </div>

                    <div className="bg-gray-700 rounded-lg p-4">
                      <div className="text-gray-400 text-sm mb-1">Entry Price</div>
                      <div className="text-2xl font-bold text-white">
                        ${calculated.entry_price.toLocaleString()}
                      </div>
                    </div>

                    <div className="bg-green-900/30 border border-green-700 rounded-lg p-4">
                      <div className="text-green-400 text-sm mb-1">Take Profit</div>
                      <div className="text-2xl font-bold text-green-400">
                        ${calculated.take_profit.toLocaleString()}
                      </div>
                      <div className="text-xs text-gray-400">
                        Reward: ${((calculated.take_profit - calculated.entry_price) * calculated.lot_size).toLocaleString()}
                      </div>
                    </div>
                  </div>

                  <div className="mt-4 p-4 bg-gray-700 rounded-lg">
                    <div className="text-sm text-gray-400">Risk/Reward Ratio</div>
                    <div className={`text-xl font-bold ${getRecommendationColor(calculated.recommendation)}`}>
                      {calculated.risk_reward_ratio.toFixed(2)}:1
                    </div>
                  </div>
                </div>

                {/* Position Sizing */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                  <h3 className="text-xl font-semibold text-white mb-4">Position Sizing</h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-gray-400">Position Size</div>
                      <div className="text-xl font-bold text-blue-400">
                        {calculated.position_size.toFixed(4)} BTC
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-gray-400">Risk Amount</div>
                      <div className="text-xl font-bold text-orange-400">
                        ${calculated.risk_amount.toLocaleString()}
                      </div>
                    </div>
                  </div>
                </div>

                {/* AI Analysis */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                  <h3 className="text-xl font-semibold text-white mb-4">AI Analysis</h3>
                  
                  <div className="space-y-4">
                    <div>
                      <div className="text-sm text-gray-400 mb-1">Recommendation</div>
                      <div className={`text-lg font-semibold ${getRecommendationColor(calculated.recommendation)}`}>
                        {calculated.recommendation}
                      </div>
                    </div>

                    <div>
                      <div className="text-sm text-gray-400 mb-1">Confidence Level</div>
                      <div className="flex items-center space-x-2">
                        <div className="flex-1 bg-gray-700 rounded-full h-2">
                          <div 
                            className={`h-2 rounded-full transition-all duration-300 ${
                              calculated.confidence >= 0.8 ? 'bg-green-500' :
                              calculated.confidence >= 0.6 ? 'bg-yellow-500' : 'bg-red-500'
                            }`}
                            style={{ width: `${calculated.confidence * 100}%` }}
                          ></div>
                        </div>
                        <span className={`text-sm font-medium ${getConfidenceColor(calculated.confidence)}`}>
                          {(calculated.confidence * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>

                    <div>
                      <div className="text-sm text-gray-400 mb-1">Market Trend</div>
                      <div className={`text-lg font-semibold ${
                        calculated.trend === 'bullish' ? 'text-green-400' :
                        calculated.trend === 'bearish' ? 'text-red-400' : 'text-yellow-400'
                      }`}>
                        {calculated.trend.toUpperCase()}
                      </div>
                    </div>

                    {calculated.key_factors && calculated.key_factors.length > 0 && (
                      <div>
                        <div className="text-sm text-gray-400 mb-2">Key Factors</div>
                        <ul className="text-sm text-gray-300 space-y-1">
                          {calculated.key_factors.map((factor, index) => (
                            <li key={index} className="flex items-start">
                              <span className="text-blue-400 mr-2">•</span>
                              {factor}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-gray-800 rounded-xl p-12 border border-gray-700 text-center">
                <FaCalculator className="text-4xl text-gray-600 mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-white mb-2">Ready to Analyze</h3>
                <p className="text-gray-400">
                  Enter your trading parameters to get AI-powered recommendations
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default TradingCalculator