import React from 'react'

const PredictionOverlay = ({ predictions }) => {
  if (!predictions) return null

  return (
    <div className="mt-4 p-4 bg-gray-700 rounded-lg">
      <h4 className="text-lg font-semibold text-white mb-2">AI Prediction Summary</h4>
      <div className="grid grid-cols-2 gap-4 text-sm">
        <div>
          <span className="text-gray-400">Confidence: </span>
          <span className="text-blue-400">{(predictions.confidence * 100).toFixed(1)}%</span>
        </div>
        <div>
          <span className="text-gray-400">Trend: </span>
          <span className={`${predictions.trend === 'bullish' ? 'text-green-400' : 'text-red-400'}`}>
            {predictions.trend.toUpperCase()}
          </span>
        </div>
      </div>
    </div>
  )
}

export default PredictionOverlay