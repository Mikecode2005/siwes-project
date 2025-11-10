import React from 'react'
import { Routes, Route } from 'react-router-dom'
import Header from './components/Header'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import TradingCalculator from './pages/TradingCalculator'
import Predictions from './pages/Predictions'
import MarketAnalysis from './pages/MarketAnalysis'
import Settings from './pages/Settings'
import './App.css'

function App() {
  return (
    <div className="App">
      <Header />
      <div className="flex h-screen pt-16">
        <Sidebar />
        <main className="flex-1 overflow-y-auto bg-gray-900">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/predictions" element={<Predictions />} />
            <Route path="/calculator" element={<TradingCalculator />} />
            <Route path="/analysis" element={<MarketAnalysis />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

export default App