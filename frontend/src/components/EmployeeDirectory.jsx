import React, { useState, useEffect } from 'react'
import { getEmployees, createEmployee, updateEmployee, deleteEmployee } from '../services/api'
import toast from 'react-hot-toast'

const EmployeeDirectory = () => {
  const [employees, setEmployees] = useState([])
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(null)
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    department: '',
    role: '',
    skill_tags: '',
    avg_resolution_time: 0,
    current_ticket_load: 0,
    availability_status: 'Available',
    is_active: true
  })
  
  useEffect(() => {
    fetchEmployees()
  }, [])
  
  const fetchEmployees = async () => {
    try {
      const response = await getEmployees()
      setEmployees(response.data)
    } catch (error) {
      toast.error('Failed to load employees')
    } finally {
      setLoading(false)
    }
  }
  
  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      if (editing) {
        await updateEmployee(editing, formData)
        toast.success('Employee updated')
      } else {
        await createEmployee(formData)
        toast.success('Employee created')
      }
      fetchEmployees()
      resetForm()
    } catch (error) {
      toast.error('Operation failed')
    }
  }
  
  const handleDelete = async (id) => {
    if (confirm('Deactivate this employee?')) {
      try {
        await deleteEmployee(id)
        toast.success('Employee deactivated')
        fetchEmployees()
      } catch (error) {
        toast.error('Failed to deactivate')
      }
    }
  }
  
  const resetForm = () => {
    setEditing(null)
    setFormData({
      name: '',
      email: '',
      department: '',
      role: '',
      skill_tags: '',
      avg_resolution_time: 0,
      current_ticket_load: 0,
      availability_status: 'Available',
      is_active: true
    })
  }
  
  const editEmployee = (emp) => {
    setEditing(emp.id)
    setFormData(emp)
  }
  
  if (loading) return <div className="text-center py-8">Loading employees...</div>
  
  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Employee Directory</h1>
      
      <div className="grid md:grid-cols-3 gap-6">
        {/* Form */}
        <div className="md:col-span-1">
          <div className="card">
            <h2 className="text-xl font-semibold mb-4">{editing ? 'Edit Employee' : 'Add Employee'}</h2>
            <form onSubmit={handleSubmit} className="space-y-3">
              <input
                type="text"
                placeholder="Name"
                value={formData.name}
                onChange={(e) => setFormData({...formData, name: e.target.value})}
                className="w-full px-3 py-2 border rounded-md"
                required
              />
              <input
                type="email"
                placeholder="Email"
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                className="w-full px-3 py-2 border rounded-md"
                required
              />
              <input
                type="text"
                placeholder="Department"
                value={formData.department}
                onChange={(e) => setFormData({...formData, department: e.target.value})}
                className="w-full px-3 py-2 border rounded-md"
                required
              />
              <input
                type="text"
                placeholder="Role"
                value={formData.role}
                onChange={(e) => setFormData({...formData, role: e.target.value})}
                className="w-full px-3 py-2 border rounded-md"
                required
              />
              <input
                type="text"
                placeholder="Skill Tags (comma-separated)"
                value={formData.skill_tags}
                onChange={(e) => setFormData({...formData, skill_tags: e.target.value})}
                className="w-full px-3 py-2 border rounded-md"
              />
              <select
                value={formData.availability_status}
                onChange={(e) => setFormData({...formData, availability_status: e.target.value})}
                className="w-full px-3 py-2 border rounded-md"
              >
                <option>Available</option>
                <option>Busy</option>
                <option>On Leave</option>
              </select>
              <div className="flex gap-2">
                <button type="submit" className="btn-primary flex-1">
                  {editing ? 'Update' : 'Create'}
                </button>
                {editing && (
                  <button type="button" onClick={resetForm} className="btn-secondary">
                    Cancel
                  </button>
                )}
              </div>
            </form>
          </div>
        </div>
        
        {/* Employee List */}
        <div className="md:col-span-2">
          <div className="card">
            <h2 className="text-xl font-semibold mb-4">Employees</h2>
            <div className="space-y-3">
              {employees.map(emp => (
                <div key={emp.id} className="border rounded-lg p-4 hover:shadow-md transition">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-semibold">{emp.name}</h3>
                      <p className="text-sm text-gray-600">{emp.email}</p>
                      <p className="text-sm"><span className="font-medium">Dept:</span> {emp.department}</p>
                      <p className="text-sm"><span className="font-medium">Skills:</span> {emp.skill_tags}</p>
                      <div className="flex gap-2 mt-2 text-xs">
                        <span className={`px-2 py-1 rounded-full ${
                          emp.availability_status === 'Available' ? 'bg-green-100 text-green-800' :
                          emp.availability_status === 'Busy' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {emp.availability_status}
                        </span>
                        <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded-full">
                          Load: {emp.current_ticket_load}
                        </span>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <button onClick={() => editEmployee(emp)} className="text-blue-600 hover:text-blue-800">
                        Edit
                      </button>
                      <button onClick={() => handleDelete(emp.id)} className="text-red-600 hover:text-red-800">
                        Deactivate
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default EmployeeDirectory