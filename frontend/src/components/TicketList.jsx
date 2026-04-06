import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getTickets } from '../services/api'
import { formatDistanceToNow } from 'date-fns'

const TicketList = () => {
  const [tickets, setTickets] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')
  
  useEffect(() => {
    fetchTickets()
  }, [])
  
  const fetchTickets = async () => {
    try {
      const response = await getTickets()
      setTickets(response.data)
    } catch (error) {
      console.error('Failed to fetch tickets:', error)
    } finally {
      setLoading(false)
    }
  }
  
  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'bg-red-100 text-red-800',
      high: 'bg-orange-100 text-orange-800',
      medium: 'bg-yellow-100 text-yellow-800',
      low: 'bg-green-100 text-green-800'
    }
    return colors[severity] || 'bg-gray-100 text-gray-800'
  }
  
  const getStatusColor = (status) => {
    const colors = {
      new: 'bg-purple-100 text-purple-800',
      assigned: 'bg-blue-100 text-blue-800',
      in_progress: 'bg-indigo-100 text-indigo-800',
      pending_info: 'bg-yellow-100 text-yellow-800',
      resolved: 'bg-green-100 text-green-800',
      closed: 'bg-gray-100 text-gray-800'
    }
    return colors[status] || 'bg-gray-100 text-gray-800'
  }
  
  const filteredTickets = filter === 'all' 
    ? tickets 
    : tickets.filter(t => t.status === filter)
  
  if (loading) {
    return <div className="text-center py-8">Loading tickets...</div>
  }
  
  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Tickets</h1>
        <Link to="/tickets/new" className="btn-primary">
          + New Ticket
        </Link>
      </div>
      
      <div className="mb-4 flex gap-2">
        {['all', 'new', 'assigned', 'in_progress', 'resolved', 'closed'].map(status => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            className={`px-3 py-1 rounded-md capitalize ${
              filter === status 
                ? 'bg-blue-600 text-white' 
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            {status}
          </button>
        ))}
      </div>
      
      <div className="space-y-3">
        {filteredTickets.map(ticket => (
          <Link key={ticket.id} to={`/tickets/${ticket.id}`}>
            <div className="card hover:shadow-lg transition-shadow cursor-pointer">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold mb-1">{ticket.title}</h3>
                  <p className="text-gray-600 text-sm mb-2">{ticket.ai_summary}</p>
                  <div className="flex gap-2 text-sm">
                    <span className={`px-2 py-1 rounded-full text-xs ${getSeverityColor(ticket.severity)}`}>
                      {ticket.severity.toUpperCase()}
                    </span>
                    <span className={`px-2 py-1 rounded-full text-xs ${getStatusColor(ticket.status)}`}>
                      {ticket.status.replace('_', ' ').toUpperCase()}
                    </span>
                    <span className="text-gray-500 text-xs">
                      {formatDistanceToNow(new Date(ticket.created_at), { addSuffix: true })}
                    </span>
                  </div>
                </div>
                {ticket.auto_resolved && (
                  <div className="ml-4">
                    <span className="text-green-600 text-sm">🤖 Auto-resolved</span>
                  </div>
                )}
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}

export default TicketList