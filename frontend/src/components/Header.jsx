import React, { useState, useEffect } from 'react'
import { FaBitcoin, FaBell, FaUser, FaCog } from 'react-icons/fa'
import { useQuery } from 'react-query'
import axios from 'axios'
import './Header.css'

const Header = () => {
  const [currentTime, setCurrentTime] = useState(new Date())
  const [priceClass, setPriceClass] = useState('')

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date())
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  // Fetch current Bitcoin price
  const { data: priceData, isLoading } = useQuery(
    'currentPrice',
    async () => {
      const response = await axios.get('/api/current-price')
      return response.data
    },
    {
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  )

  // Animate price changes
  useEffect(() => {
    if (priceData?.price) {
      setPriceClass('price-up')
      const timer = setTimeout(() => setPriceClass(''), 500)
      return () => clearTimeout(timer)
    }
  }, [priceData?.price])

  return (
    <header className="header fixed top-0 left-0 right-0 z-50 bg-gray-900 border-b border-gray-700 shadow-lg">
      <div className="flex items-center justify-between px-6 py-4">
        {/* Logo and Title */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center justify-center w-10 h-10 bg-gradient-to-br from-orange-400 to-orange-600 rounded-full">
            <FaBitcoin className="text-white text-xl" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white">Bitcoin Prediction AI</h1>
            <p className="text-sm text-gray-400">Advanced Trading Analytics</p>
          </div>
        </div>

        {/* Current Price and Time */}
        <div className="flex items-center space-x-6">
          <div className="text-right">
            <div className="text-sm text-gray-400">Current BTC Price</div>
            <div className={`text-2xl font-bold text-white ${priceClass}`}>
              ${isLoading ? '...' : priceData?.price?.toLocaleString() || '50,000'}
            </div>
          </div>

          <div className="text-right">
            <div className="text-sm text-gray-400">Last Updated</div>
            <div className="text-lg font-semibold text-white">
              {currentTime.toLocaleTimeString()}
            </div>
          </div>
        </div>

        {/* User Actions */}
        <div className="flex items-center space-x-4">
          <button className="p-2 text-gray-400 hover:text-white transition-colors">
            <FaBell className="text-lg" />
          </button>
          <button className="p-2 text-gray-400 hover:text-white transition-colors">
            <FaCog className="text-lg" />
          </button>
          <button className="flex items-center space-x-2 p-2 text-gray-400 hover:text-white transition-colors">
            <FaUser className="text-lg" />
            <span className="text-sm">Account</span>
          </button>
        </div>
      </div>
    </header>
  )
}

export default Header