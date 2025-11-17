/**
 * Portfolio optimization service.
 */
import apiClient, { API_ENDPOINTS } from './api';
import type {
  PortfolioOptimizationRequest,
  PortfolioOptimizationResponse,
  JobStatus,
} from '../types/api';

/**
 * Optimize portfolio synchronously.
 */
export async function optimizePortfolio(
  request: PortfolioOptimizationRequest
): Promise<PortfolioOptimizationResponse> {
  const response = await apiClient.post<PortfolioOptimizationResponse>(
    API_ENDPOINTS.portfolio.optimize,
    request
  );
  return response.data;
}

/**
 * Start async portfolio optimization.
 */
export async function optimizePortfolioAsync(
  request: PortfolioOptimizationRequest
): Promise<{ job_id: string; status: string }> {
  const response = await apiClient.post<{ job_id: string; status: string }>(
    API_ENDPOINTS.portfolio.optimizeAsync,
    request
  );
  return response.data;
}

/**
 * Get job status.
 */
export async function getJobStatus(jobId: string): Promise<JobStatus> {
  const response = await apiClient.get<JobStatus>(
    API_ENDPOINTS.portfolio.status(jobId)
  );
  return response.data;
}

/**
 * Get job result.
 */
export async function getJobResult(
  jobId: string
): Promise<PortfolioOptimizationResponse> {
  const response = await apiClient.get<PortfolioOptimizationResponse>(
    API_ENDPOINTS.portfolio.result(jobId)
  );
  return response.data;
}

/**
 * Get solver information.
 */
export async function getSolverInfo(): Promise<any> {
  const response = await apiClient.get(API_ENDPOINTS.portfolio.info);
  return response.data;
}



