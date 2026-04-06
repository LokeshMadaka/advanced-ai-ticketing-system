import React, { useState, useEffect } from 'react'
import { getAnalytics } from '../services/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell, LineChart, Line } from 'recharts'

const AnalyticsDashboard = () => {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  
  useEffect(() => {
    fetchAnalytics()
    const interval = setInterval(fetchAnalytics, 30000) // Refresh every 30s
    return () => clearInterval(interval)
  }, [])
  
  const fetchAnalytics = async () => {
    try {
      const response = await getAnalytics()
      setAnalytics(response.data)
    } catch (error) {
      console.error('Failed to load analytics:', error)
    } finally {
      setLoading(false)
    }
  }
  
  if (loading) return <div className="text-center py-8">Loading analytics...</div>
  if (!analytics) return null
  
  const pieData = analytics.department_breakdown.map(dept => ({
    name: dept.department,
    value: dept.open_tickets
  }))
  
  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D']
  
  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Analytics Dashboard</h1>
      
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div className="card">
          <p className="text-sm text-gray-600">Total Tickets</p>
          <p className="text-3xl font-bold">{analytics.total_tickets}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Open Tickets</p>
          <p className="text-3xl font-bold text-yellow-600">{analytics.open_tickets}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Auto-Resolved</p>
          <p className="text-3xl font-bold text-green-600">{analytics.auto_resolved_tickets}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Auto-Resolution Success</p>
          <p className="text-3xl font-bold text-blue-600">{analytics.auto_resolution_success_rate}%</p>
        </div>
      </div>
      
      {/* Charts */}
      <div className="grid md:grid-cols-2 gap-6 mb-6">
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Department Load Breakdown</h2>
          <BarChart width={400} height={300} data={analytics.department_breakdown}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="department" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="open_tickets" fill="#8884d8" name="Open Tickets" />
            <Bar dataKey="resolved_tickets" fill="#82ca9d" name="Resolved" />
          </BarChart>
        </div>
        
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Open Tickets by Department</h2>
          <PieChart width={400} height={300}>
            <Pie
              data={pieData}
              cx={200}
              cy={150}
              labelLine={false}
              label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {pieData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </div>
      </div>
      
      <div className="grid md:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Top 5 Categories (This Week)</h2>
          <div className="space-y-2">
            {analytics.top_categories.map((cat, idx) => (
              <div key={idx} className="flex justify-between items-center border-b py-2">
                <span className="capitalize">{cat.category}</span>
                <span className="font-semibold">{cat.count} tickets</span>
              </div>
            ))}
          </div>
        </div>
        
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Average Resolution Time by Department</h2>
          <div className="space-y-2">
            {Object.entries(analytics.avg_resolution_time_by_dept).map(([dept, time]) => (
              <div key={dept} className="flex justify-between items-center border-b py-2">
                <span>{dept}</span>
                <span className="font-semibold">{time} hours</span>
              </div>
            ))}
          </div>
        </div>
      </div>
      
      <div className="mt-6 p-4 bg-yellow-50 rounded-lg">
        <h3 className="font-semibold text-yellow-800 mb-2">⚠️ Escalation Alert</h3>
        <p className="text-sm text-yellow-700">
          {analytics.escalated_tickets} tickets have been auto-escalated in the last 7 days due to no response within 2 hours.
        </p>
      </div>
    </div>
  )
}

export default AnalyticsDashboard