import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getTicket, updateTicket, addNote, submitFeedback, getTimeline } from '../services/api'
import toast from 'react-hot-toast'

const TicketDetail = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [ticket, setTicket] = useState(null)
  const [timeline, setTimeline] = useState([])
  const [loading, setLoading] = useState(true)
  const [note, setNote] = useState('')
  const [updating, setUpdating] = useState(false)
  
  useEffect(() => {
    fetchTicket()
    fetchTimeline()
  }, [id])
  
  const fetchTicket = async () => {
    try {
      const response = await getTicket(id)
      setTicket(response.data)
    } catch (error) {
      toast.error('Failed to load ticket')
      navigate('/tickets')
    } finally {
      setLoading(false)
    }
  }
  
  const fetchTimeline = async () => {
    try {
      const response = await getTimeline(id)
      setTimeline(response.data)
    } catch (error) {
      console.error('Failed to load timeline:', error)
    }
  }
  
  const handleStatusChange = async (newStatus) => {
    setUpdating(true)
    try {
      await updateTicket(id, { status: newStatus })
      toast.success(`Status updated to ${newStatus}`)
      fetchTicket()
    } catch (error) {
      toast.error('Failed to update status')
    } finally {
      setUpdating(false)
    }
  }
  
  const handleAddNote = async () => {
    if (!note.trim()) return
    setUpdating(true)
    try {
      await addNote(id, { note, created_by: 'Admin User' })
      toast.success('Note added')
      setNote('')
      fetchTimeline()
    } catch (error) {
      toast.error('Failed to add note')
    } finally {
      setUpdating(false)
    }
  }
  
  const handleFeedback = async (helpful) => {
    try {
      await submitFeedback(id, helpful)
      toast.success('Thank you for your feedback!')
      fetchTicket()
    } catch (error) {
      toast.error('Failed to submit feedback')
    }
  }
  
  if (loading) return <div className="text-center py-8">Loading...</div>
  if (!ticket) return null
  
  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex justify-between items-start mb-6">
        <h1 className="text-3xl font-bold">Ticket #{ticket.id}</h1>
        <button onClick={() => navigate('/tickets')} className="btn-secondary">
          Back
        </button>
      </div>
      
      <div className="space-y-6">
        {/* Main Ticket Info */}
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">{ticket.title}</h2>
          <div className="space-y-3">
            <div>
              <span className="font-medium">Description:</span>
              <p className="text-gray-700 mt-1">{ticket.description}</p>
            </div>
            <div>
              <span className="font-medium">AI Summary:</span>
              <p className="text-gray-700 mt-1">{ticket.ai_summary}</p>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div><span className="font-medium">Category:</span> {ticket.category}</div>
              <div><span className="font-medium">Severity:</span> {ticket.severity}</div>
              <div><span className="font-medium">Sentiment:</span> {ticket.sentiment}</div>
              <div><span className="font-medium">Confidence:</span> {ticket.confidence_score}%</div>
              <div><span className="font-medium">Est. Resolution:</span> {ticket.estimated_resolution_time} hours</div>
              <div><span className="font-medium">Created:</span> {new Date(ticket.created_at).toLocaleString()}</div>
            </div>
          </div>
        </div>
        
        {/* Auto-response if resolved */}
        {ticket.auto_resolved && ticket.auto_response && (
          <div className="card bg-green-50 border border-green-200">
            <h3 className="font-semibold text-green-800 mb-2">🤖 Auto-Resolution Response</h3>
            <p className="text-green-700 whitespace-pre-wrap">{ticket.auto_response}</p>
            {!ticket.auto_resolution_feedback && (
              <div className="mt-4 flex gap-3">
                <span className="text-sm text-gray-600">Was this helpful?</span>
                <button onClick={() => handleFeedback(true)} className="text-green-600 hover:text-green-700">Yes</button>
                <button onClick={() => handleFeedback(false)} className="text-red-600 hover:text-red-700">No</button>
              </div>
            )}
            {ticket.auto_resolution_feedback !== null && (
              <p className="mt-2 text-sm text-gray-600">
                Feedback: {ticket.auto_resolution_feedback ? '✓ Helpful' : '✗ Not helpful'}
              </p>
            )}
          </div>
        )}
        
        {/* Status Management */}
        <div className="card">
          <h3 className="font-semibold mb-3">Status Management</h3>
          <div className="flex gap-2 flex-wrap">
            {['new', 'assigned', 'in_progress', 'pending_info', 'resolved', 'closed'].map(status => (
              <button
                key={status}
                onClick={() => handleStatusChange(status)}
                disabled={updating || ticket.status === status}
                className={`px-3 py-1 rounded-md text-sm capitalize ${
                  ticket.status === status
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                } disabled:opacity-50`}
              >
                {status.replace('_', ' ')}
              </button>
            ))}
          </div>
        </div>
        
        {/* Internal Notes */}
        <div className="card">
          <h3 className="font-semibold mb-3">Internal Notes</h3>
          <div className="space-y-3 mb-4">
            {timeline.filter(e => e.action === 'Internal Note Added').map(event => (
              <div key={event.id} className="bg-gray-50 p-3 rounded">
                <p className="text-sm text-gray-600">{event.description}</p>
                <p className="text-xs text-gray-400 mt-1">{new Date(event.created_at).toLocaleString()}</p>
              </div>
            ))}
          </div>
          <textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            placeholder="Add internal note..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md mb-2"
            rows={3}
          />
          <button onClick={handleAddNote} disabled={updating} className="btn-secondary">
            Add Note
          </button>
        </div>
        
        {/* Timeline */}
        <div className="card">
          <h3 className="font-semibold mb-3">Timeline</h3>
          <div className="space-y-2">
            {timeline.map(event => (
              <div key={event.id} className="border-l-2 border-blue-300 pl-3 py-1">
                <p className="text-sm font-medium">{event.action}</p>
                <p className="text-xs text-gray-500">{event.description}</p>
                <p className="text-xs text-gray-400">{new Date(event.created_at).toLocaleString()}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export default TicketDetail