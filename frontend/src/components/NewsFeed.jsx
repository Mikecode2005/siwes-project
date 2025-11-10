import React from 'react'
import { FaExternalLinkAlt } from 'react-icons/fa'

const NewsFeed = ({ data, isLoading }) => {
  if (isLoading) return <div className="p-4">Loading news...</div>

  const news = data?.news || []

  return (
    <div className="space-y-3">
      {news.map((item, index) => (
        <div key={index} className="p-3 bg-gray-700 rounded-lg">
          <h4 className="text-sm font-medium text-white mb-1">{item.title}</h4>
          <p className="text-xs text-gray-400 mb-2">{item.description}</p>
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-500">{item.source}</span>
            <a 
              href={item.url} 
              target="_blank" 
              rel="noopener noreferrer"
              className="text-blue-400 text-xs hover:text-blue-300 flex items-center"
            >
              Read more <FaExternalLinkAlt className="ml-1" />
            </a>
          </div>
        </div>
      ))}
    </div>
  )
}

export default NewsFeed