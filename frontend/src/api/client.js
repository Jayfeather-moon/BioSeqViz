/** 前后端分离 API 客户端：所有数据经 /api 与 Flask 服务端交互，不直连数据库。 */
import axios from 'axios'

const http = axios.create({ baseURL: '/api', timeout: 20000 })
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('bsv_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export const api = {
  login: (username, password) => http.post('/auth/login', { username, password }).then(r => r.data),
  register: (username, password) => http.post('/auth/register', { username, password }).then(r => r.data),
  me: () => http.get('/auth/me').then(r => r.data),

  sequences: (params = {}) => http.get('/sequences', { params }).then(r => r.data),
  sequence: (id) => http.get(`/sequences/${id}`).then(r => r.data),
  createSequence: (payload) => http.post('/sequences', payload).then(r => r.data),
  updateSequence: (id, payload) => http.put(`/sequences/${id}`, payload).then(r => r.data),
  deleteSequence: (id) => http.delete(`/sequences/${id}`).then(r => r.data),
  importFasta: (fasta_text) => http.post('/sequences/import', { fasta_text }).then(r => r.data),
  annotations: (id) => http.get(`/sequences/${id}/annotations`).then(r => r.data),
  addAnnotation: (id, payload) => http.post(`/sequences/${id}/annotations`, payload).then(r => r.data),

  tags: () => http.get('/tags').then(r => r.data),
  createTag: (payload) => http.post('/tags', payload).then(r => r.data),
  attachTag: (id, payload) => http.post(`/sequences/${id}/tags`, payload).then(r => r.data),
  addCollection: (payload) => http.post('/collections', payload).then(r => r.data),
  removeCollection: (id) => http.delete(`/collections/${id}`).then(r => r.data),
  myCollections: () => http.get('/me/collections').then(r => r.data),

  overview: (sequence_ids) => http.post('/analysis/overview', { sequence_ids }).then(r => r.data),
  quality: (sequence_ids) => http.post('/analysis/quality', { sequence_ids }).then(r => r.data),
  volcano: (params) => http.post('/analysis/volcano', params).then(r => r.data),
  dose: (params) => http.post('/analysis/dose', params).then(r => r.data),
  km: (gene) => http.post('/analysis/km', { gene }).then(r => r.data),
  plate: (size) => http.post('/analysis/plate', { size }).then(r => r.data),
  saveAnalysis: (payload) => http.post('/analysis/save', payload).then(r => r.data),
  analysisHistory: () => http.get('/analysis/history').then(r => r.data),
  logs: () => http.get('/logs').then(r => r.data),
}

export default http
