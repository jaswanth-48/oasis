import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000' });

export const getUseCases      = ()           => api.get('/usecases');
export const createFromText   = (text)       => api.post('/usecases/from-text', { text });
export const getUseCase       = (id)         => api.get(`/usecases/${id}`);
export const updateUseCase    = (id, data)   => api.put(`/usecases/${id}`, data);
export const deleteUseCase    = (id)         => api.delete(`/usecases/${id}`);
export const getGate          = (ucId, g)    => api.get(`/usecases/${ucId}/gate/${g}`);
export const saveGate         = (ucId, g, d) => api.post(`/usecases/${ucId}/gate/${g}`, d);
export const getScore         = (id)         => api.get(`/usecases/${id}/score`);
export const autofillGate     = (ucId, g)    => api.post(`/usecases/${ucId}/autofill/${g}`);
export const autofillAllGates = (ucId)       => api.post(`/usecases/${ucId}/autofill-all`);
export const aiSuggest        = (prompt)     => api.post('/ai/suggest', { prompt });
export const debugGate        = (ucId, g)    => api.get(`/debug/gate/${ucId}/${g}`);

export default api;


api.interceptors.request.use(request => {
  console.log(`[API] ${request.method.toUpperCase()} ${request.url}`, request.params || request.data);
  return request;
});
api.interceptors.response.use(response => {
  console.log(`[API] Response for ${response.config.url}:`, response.status);
  return response;
});
