/**
 * API client service for portfolio optimization API.
 */
import axios, { AxiosInstance, AxiosError, AxiosRequestConfig } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Create configured axios instance.
 */
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Request interceptor for adding auth tokens, etc.
 */
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if available
    // const token = localStorage.getItem('token');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

/**
 * Response interceptor for error handling.
 */
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError) => {
    // Handle common errors
    if (error.response) {
      // Server responded with error status
      const status = error.response.status;
      const data = error.response.data as any;
      
      switch (status) {
        case 400:
          console.error('Bad Request:', data?.detail || data?.message);
          break;
        case 401:
          console.error('Unauthorized');
          // Handle auth error
          break;
        case 404:
          console.error('Not Found:', error.config?.url);
          break;
        case 500:
          console.error('Server Error:', data?.detail || data?.message);
          break;
        default:
          console.error('API Error:', data?.detail || data?.message || error.message);
      }
    } else if (error.request) {
      // Request made but no response
      console.error('Network Error: No response from server');
    } else {
      // Error in request setup
      console.error('Request Error:', error.message);
    }
    
    return Promise.reject(error);
  }
);

export default apiClient;

/**
 * API endpoints.
 */
export const API_ENDPOINTS = {
  // Portfolio
  portfolio: {
    optimize: '/api/portfolio/optimize',
    optimizeAsync: '/api/portfolio/optimize/async',
    status: (jobId: string) => `/api/portfolio/status/${jobId}`,
    result: (jobId: string) => `/api/portfolio/result/${jobId}`,
    info: '/api/portfolio/info',
  },
  // Data
  data: {
    assets: '/api/data/assets',
    returns: '/api/data/returns',
    covariance: '/api/data/covariance',
    factorModel: '/api/data/factor-model',
    expectedReturns: '/api/data/expected-returns',
  },
  // Benchmark
  benchmark: {
    compare: '/api/benchmark/compare',
    results: (benchmarkId: string) => `/api/benchmark/results/${benchmarkId}`,
    allResults: '/api/benchmark/results',
  },
};



