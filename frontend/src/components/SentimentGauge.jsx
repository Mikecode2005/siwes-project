import React from 'react'

const SentimentGauge = ({ data, isLoading }) => {
  if (isLoading) return <div className="p-4">Loading sentiment...</div>

  const sentimentScore = data?.overall_score || 0
  const sentimentLabel = data?.sentiment_label || 'neutral'

  const getSentimentColor = () => {
    if (sentimentScore > 0.3) return 'text-green-400'
    if (sentimentScore > 0.1) return 'text-yellow-400'
    if (sentimentScore > -0.1) return 'text-gray-400'
    if (sentimentScore > -0.3) return 'text-orange-400'
    return 'text-red-400'
  }

  return (
    <div className="p-4">
      <div className="text-center mb-4">
        <div className={`text-3xl font-bold ${getSentimentColor()}`}>
          {sentimentLabel.toUpperCase()}
        </div>
        <div className="text-sm text-gray-400">
          Score: {sentimentScore.toFixed(3)}
        </div>
      </div>
      
      {data?.key_factors && (
        <div className="space-y-2">
          <div className="text-sm text-gray-400">Key Factors:</div>
          {data.key_factors.map((factor, index) => (
            <div key={index} className="text-xs text-gray-300">
              • {factor}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default SentimentGauge