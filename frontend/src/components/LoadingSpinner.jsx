import React from 'react'
import { FaSpinner } from 'react-icons/fa'

const LoadingSpinner = ({ size = 'medium', text = 'Loading...' }) => {
  const sizeClasses = {
    small: 'w-4 h-4',
    medium: 'w-8 h-8',
    large: 'w-12 h-12',
  }

  return (
    <div className="flex flex-col items-center justify-center p-8">
      <FaSpinner 
        className={`${sizeClasses[size]} text-blue-500 animate-spin mb-2`}
      />
      <p className="text-gray-400 text-sm">{text}</p>
    </div>
  )
}

export default LoadingSpinner