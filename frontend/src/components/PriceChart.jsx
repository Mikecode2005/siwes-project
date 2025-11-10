import React from 'react'
import { Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'
import { useQuery } from 'react-query'
import axios from 'axios'
import LoadingSpinner from './LoadingSpinner'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const PriceChart = ({ timeframe, showPredictions, predictions, isLoading }) => {
  const { data: historicalData, isLoading: historicalLoading } = useQuery(
    ['historicalData', timeframe],
    async () => {
      const response = await axios.get(`/api/historical-data?days=30`)
      return response.data
    }
  )

  if (historicalLoading || isLoading) {
    return <LoadingSpinner />
  }

  // Prepare chart data
  const prepareChartData = () => {
    const historical = historicalData?.data || []
    
    const labels = historical.map(item => 
      new Date(item.timestamp).toLocaleDateString()
    )
    
    const prices = historical.map(item => item.close)
    
    const datasets = [
      {
        label: 'Bitcoin Price',
        data: prices,
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        fill: true,
        tension: 0.4,
        pointRadius: 0,
        pointHoverRadius: 6,
        borderWidth: 2,
      }
    ]

    // Add predictions if available
    if (showPredictions && predictions?.predicted_prices) {
      const predictionLabels = predictions.dates.map(date => 
        new Date(date).toLocaleDateString()
      )
      
      // Combine historical and prediction labels
      const combinedLabels = [...labels, ...predictionLabels]
      
      // Pad historical data with nulls for predictions
      const historicalWithPadding = [...prices, ...Array(predictions.predicted_prices.length).fill(null)]
      
      // Create prediction dataset
      const predictionDataset = {
        label: 'AI Prediction',
        data: [...Array(prices.length).fill(null), ...predictions.predicted_prices],
        borderColor: 'rgb(249, 115, 22)',
        backgroundColor: 'rgba(249, 115, 22, 0.1)',
        borderDash: [5, 5],
        tension: 0.4,
        pointRadius: 0,
        pointHoverRadius: 6,
        borderWidth: 2,
      }

      return {
        labels: combinedLabels,
        datasets: [
          { ...datasets[0], data: historicalWithPadding },
          predictionDataset
        ]
      }
    }

    return {
      labels,
      datasets
    }
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    plugins: {
      legend: {
        display: true,
        labels: {
          color: '#ffffff',
          usePointStyle: true,
          padding: 20,
        },
      },
      tooltip: {
        backgroundColor: 'rgba(17, 24, 39, 0.9)',
        titleColor: '#ffffff',
        bodyColor: '#ffffff',
        borderColor: '#374151',
        borderWidth: 1,
        padding: 12,
        cornerRadius: 8,
        displayColors: true,
        callbacks: {
          label: function(context) {
            return `${context.dataset.label}: $${context.parsed.y.toLocaleString()}`
          }
        }
      },
    },
    scales: {
      x: {
        display: true,
        grid: {
          color: 'rgba(255, 255, 255, 0.1)',
        },
        ticks: {
          color: '#9ca3af',
          maxTicksLimit: 10,
        },
      },
      y: {
        display: true,
        grid: {
          color: 'rgba(255, 255, 255, 0.1)',
        },
        ticks: {
          color: '#9ca3af',
          callback: function(value) {
            return '$' + value.toLocaleString()
          }
        },
      },
    },
    elements: {
      point: {
        hoverBorderWidth: 2,
        hoverBackgroundColor: '#ffffff',
      },
    },
  }

  return (
    <div className="price-chart-container" style={{ height: '400px' }}>
      <Line data={prepareChartData()} options={options} />
    </div>
  )
}

export default PriceChart