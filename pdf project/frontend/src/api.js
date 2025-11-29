/**
 * API client for backend communication
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Upload PDF file
 * @param {File} file - PDF file to upload
 * @param {string} language - Language code (en, hi, mr)
 * @returns {Promise<{job_id: string, status: string}>}
 */
export const uploadPDF = async (file, language = 'en') => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('language', language);

  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

/**
 * Get job status and results
 * @param {string} jobId - Job identifier
 * @returns {Promise<Object>}
 */
export const getJobStatus = async (jobId) => {
  const response = await api.get(`/job/${jobId}`);
  return response.data;
};

/**
 * Download audio file
 * @param {string} jobId - Job identifier
 * @returns {string} - URL to download audio
 */
export const getAudioUrl = (jobId) => {
  return `${API_BASE_URL}/download/audio/${jobId}`;
};

/**
 * Download JSON results
 * @param {string} jobId - Job identifier
 * @returns {string} - URL to download JSON
 */
export const getJsonUrl = (jobId) => {
  return `${API_BASE_URL}/download/json/${jobId}`;
};

