import React from 'react'
import { NavLink } from 'react-router-dom'
import { 
  FaChartLine, 
  FaCalculator, 
  FaNewspaper, 
  FaCog, 
  FaHome,
  FaChartBar,  // Changed from FaTrendingUp
  FaWallet,
  FaExchangeAlt
} from 'react-icons/fa'
import './Sidebar.css'

const Sidebar = () => {
  const navItems = [
    { path: '/', icon: FaHome, label: 'Dashboard', description: 'Overview & Charts' },
    { path: '/predictions', icon: FaChartBar, label: 'Predictions', description: 'AI Forecasts' }, // Fixed icon
    { path: '/calculator', icon: FaCalculator, label: 'Trading Calculator', description: 'Risk Analysis' },
    { path: '/analysis', icon: FaChartLine, label: 'Market Analysis', description: 'Technical Indicators' },
    { path: '/news', icon: FaNewspaper, label: 'News & Sentiment', description: 'Market News' },
    { path: '/settings', icon: FaCog, label: 'Settings', description: 'Configuration' }
  ]

  return (
    <aside className="sidebar fixed left-0 top-16 h-full w-64 bg-gray-800 border-r border-gray-700">
      <div className="p-4">
        <div className="mb-6">
          <h2 className="text-lg font-semibold text-white mb-1">Navigation</h2>
          <p className="text-sm text-gray-400">Explore all features</p>
        </div>
        
        <nav className="space-y-2">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `nav-item flex items-center space-x-3 p-3 rounded-lg transition-all duration-200 ${isActive ? 'active' : 'hover:bg-gray-700'}`
              }
            >
              <item.icon className="w-5 h-5" />
              <div>
                <div className="font-medium text-sm">{item.label}</div>
                <div className="text-xs text-gray-400">{item.description}</div>
              </div>
            </NavLink>
          ))}
        </nav>
      </div>

      {/* Quick Stats */}
      <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-700">
        <div className="space-y-3">
          <div className="text-xs text-gray-400 mb-2">Quick Stats</div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-300">24h Change</span>
            <span className="text-green-400">+2.4%</span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-300">Volume</span>
            <span className="text-blue-400">$2.4B</span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-300">Sentiment</span>
            <span className="text-orange-400">Bullish</span>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar