/**
 * Custom hook for portfolio optimization.
 */
import { useState, useCallback } from 'react';
import { usePortfolio } from '../context/PortfolioContext';
import { optimizePortfolio, optimizePortfolioAsync } from '../services/portfolioService';
import type { PortfolioOptimizationRequest } from '../types/api';

export function usePortfolioOptimization() {
  const { setRequest, setResponse, setLoading, setError } = usePortfolio();
  const [isOptimizing, setIsOptimizing] = useState(false);

  const optimize = useCallback(
    async (request: PortfolioOptimizationRequest) => {
      setIsOptimizing(true);
      setLoading(true);
      setError(null);

      try {
        setRequest(request);
        const response = await optimizePortfolio(request);
        setResponse(response);
        return response;
      } catch (err: any) {
        const errorMessage =
          err.response?.data?.detail || err.message || 'Optimization failed';
        setError(errorMessage);
        throw err;
      } finally {
        setIsOptimizing(false);
        setLoading(false);
      }
    },
    [setRequest, setResponse, setLoading, setError]
  );

  const optimizeAsync = useCallback(
    async (request: PortfolioOptimizationRequest) => {
      setIsOptimizing(true);
      setLoading(true);
      setError(null);

      try {
        setRequest(request);
        const result = await optimizePortfolioAsync(request);
        return result.job_id;
      } catch (err: any) {
        const errorMessage =
          err.response?.data?.detail || err.message || 'Failed to start optimization';
        setError(errorMessage);
        throw err;
      } finally {
        setIsOptimizing(false);
        setLoading(false);
      }
    },
    [setRequest, setLoading, setError]
  );

  return {
    optimize,
    optimizeAsync,
    isOptimizing,
  };
}



