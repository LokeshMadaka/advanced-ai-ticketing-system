import axios from 'axios'

const API = axios.create({ baseURL: '/api' })

// Employees
export const getEmployees = () => API.get('/employees/')
export const createEmployee = (data) => API.post('/employees/', data)
export const updateEmployee = (id, data) => API.put(`/employees/${id}`, data)
export const deleteEmployee = (id) => API.delete(`/employees/${id}`)

// Tickets
export const createTicket = (data) => API.post('/tickets/', data)
export const getTickets = () => API.get('/tickets/')
export const getTicket = (id) => API.get(`/tickets/${id}`)
export const updateTicket = (id, data) => API.put(`/tickets/${id}`, data)
export const addNote = (id, note) => API.post(`/tickets/${id}/notes`, note)
export const submitFeedback = (id, helpful) => API.post(`/tickets/${id}/feedback`, { helpful })
export const getTimeline = (id) => API.get(`/tickets/${id}/timeline`)

// Analytics
export const getAnalytics = () => API.get('/analytics/')