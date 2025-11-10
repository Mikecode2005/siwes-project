import React from 'react'
import { FaArrowUp, FaArrowDown, FaDollarSign, FaChartLine } from 'react-icons/fa'

const MarketStats = ({ data }) => {
  if (!data) return null

  const stats = [
    {
      label: '24h Change',
      value: `${data.price_change_24h?.toFixed(2) || 0}%`,
      icon: data.price_change_24h >= 0 ? FaArrowUp : FaArrowDown,
      color: data.price_change_24h >= 0 ? 'text-green-400' : 'text-red-400',
      bgColor: data.price_change_24h >= 0 ? 'bg-green-900/30' : 'bg-red-900/30',
    },
    {
      label: '7d Change',
      value: `${data.price_change_7d?.toFixed(2) || 0}%`,
      icon: data.price_change_7d >= 0 ? FaArrowUp : FaArrowDown,
      color: data.price_change_7d >= 0 ? 'text-green-400' : 'text-red-400',
      bgColor: data.price_change_7d >= 0 ? 'bg-green-900/30' : 'bg-red-900/30',
    },
    {
      label: 'Market Cap',
      value: `$${(data.market_cap / 1e9 || 0).toFixed(1)}B`,
      icon: FaDollarSign,
      color: 'text-blue-400',
      bgColor: 'bg-blue-900/30',
    },
    {
      label: '24h Volume',
      value: `$${(data.volume_24h / 1e9 || 0).toFixed(1)}B`,
      icon: FaChartLine,
      color: 'text-purple-400',
      bgColor: 'bg-purple-900/30',
    }
  ]

  return (
    <>
      {stats.map((stat, index) => (
        <div key={index} className={`${stat.bgColor} border border-gray-700 rounded-xl p-4`}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">{stat.label}</span>
            <stat.icon className={`${stat.color} text-lg`} />
          </div>
          <div className={`text-2xl font-bold ${stat.color}`}>
            {stat.value}
          </div>
        </div>
      ))}
    </>
  )
}

export default MarketStats