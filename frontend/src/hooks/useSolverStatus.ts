/**
 * Custom hook for polling solver status.
 */
import { useState, useEffect, useCallback, useRef } from 'react';
import { getJobStatus, getJobResult } from '../services/portfolioService';
import { useSolver } from '../context/SolverContext';
import { usePortfolio } from '../context/PortfolioContext';
import type { JobStatus } from '../types/api';

interface UseSolverStatusOptions {
  jobId: string | null;
  pollInterval?: number;
  onComplete?: (result: any) => void;
  onError?: (error: string) => void;
}

export function useSolverStatus({
  jobId,
  pollInterval = 2000,
  onComplete,
  onError,
}: UseSolverStatusOptions) {
  const { setJobId, setJobStatus, setProcessing, setProgress } = useSolver();
  const { setResponse, setError } = usePortfolio();
  const [status, setStatus] = useState<JobStatus | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const pollStatus = useCallback(async () => {
    if (!jobId) return;

    try {
      const jobStatus = await getJobStatus(jobId);
      setStatus(jobStatus);
      setJobStatus(jobStatus);

      if (jobStatus.progress !== undefined) {
        setProgress(jobStatus.progress);
      }

      if (jobStatus.status === 'completed') {
        // Get result
        const result = await getJobResult(jobId);
        setResponse(result);
        setProcessing(false);
        if (onComplete) {
          onComplete(result);
        }
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
      } else if (jobStatus.status === 'failed') {
        setError(jobStatus.message || 'Job failed');
        setProcessing(false);
        if (onError) {
          onError(jobStatus.message || 'Job failed');
        }
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
      } else {
        setProcessing(true);
      }
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to get job status';
      setError(errorMessage);
      setProcessing(false);
      if (onError) {
        onError(errorMessage);
      }
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    }
  }, [jobId, setJobStatus, setProcessing, setProgress, setResponse, setError, onComplete, onError]);

  useEffect(() => {
    if (jobId) {
      setJobId(jobId);
      setProcessing(true);
      
      // Poll immediately
      pollStatus();

      // Set up polling interval
      intervalRef.current = setInterval(pollStatus, pollInterval);

      return () => {
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
      };
    }
  }, [jobId, pollInterval, pollStatus, setJobId, setProcessing]);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    setProcessing(false);
  }, [setProcessing]);

  return {
    status,
    stopPolling,
  };
}



