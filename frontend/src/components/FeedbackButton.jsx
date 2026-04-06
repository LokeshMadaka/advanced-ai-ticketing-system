import React from 'react'
import { submitFeedback } from '../services/api'
import toast from 'react-hot-toast'

const FeedbackButton = ({ ticketId, onFeedbackSubmitted }) => {
  const handleFeedback = async (helpful) => {
    try {
      await submitFeedback(ticketId, helpful)
      toast.success('Thank you for your feedback!')
      onFeedbackSubmitted?.()
    } catch (error) {
      toast.error('Failed to submit feedback')
    }
  }
  
  return (
    <div className="flex gap-3 items-center">
      <span className="text-sm text-gray-600">Was this resolution helpful?</span>
      <button
        onClick={() => handleFeedback(true)}
        className="px-3 py-1 bg-green-100 text-green-700 rounded-md hover:bg-green-200"
      >
        Yes
      </button>
      <button
        onClick={() => handleFeedback(false)}
        className="px-3 py-1 bg-red-100 text-red-700 rounded-md hover:bg-red-200"
      >
        No
      </button>
    </div>
  )
}

export default FeedbackButton