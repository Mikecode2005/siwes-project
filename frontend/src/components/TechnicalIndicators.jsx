import React from 'react'

const TechnicalIndicators = ({ data, isLoading }) => {
  if (isLoading) return <div className="p-4">Loading indicators...</div>

  const indicators = [
    { key: 'rsi', label: 'RSI', value: data?.rsi, format: 'number' },
    { key: 'macd', label: 'MACD', value: data?.macd, format: 'number' },
    { key: 'bb_position', label: 'BB Position', value: data?.bb_position, format: 'percent' },
    { key: 'adx', label: 'ADX', value: data?.adx, format: 'number' },
  ]

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      {indicators.map((indicator) => (
        <div key={indicator.key} className="bg-gray-700 rounded-lg p-4">
          <div className="text-sm text-gray-400">{indicator.label}</div>
          <div className="text-xl font-bold text-white">
            {indicator.format === 'percent' 
              ? `${(indicator.value * 100).toFixed(1)}%`
              : indicator.value?.toFixed(2) || 'N/A'}
          </div>
        </div>
      ))}
    </div>
  )
}

export default TechnicalIndicators