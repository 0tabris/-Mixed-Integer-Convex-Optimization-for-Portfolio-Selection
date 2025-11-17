/**
 * Solver context for state management.
 */
'use client';

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import type { JobStatus } from '../types/api';

interface SolverContextType {
  // State
  jobId: string | null;
  jobStatus: JobStatus | null;
  isProcessing: boolean;
  progress: number | null;
  
  // Actions
  setJobId: (jobId: string | null) => void;
  setJobStatus: (status: JobStatus | null) => void;
  setProcessing: (processing: boolean) => void;
  setProgress: (progress: number | null) => void;
  clearState: () => void;
}

const SolverContext = createContext<SolverContextType | undefined>(undefined);

export function SolverProvider({ children }: { children: ReactNode }) {
  const [jobId, setJobId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<JobStatus | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState<number | null>(null);

  const clearState = useCallback(() => {
    setJobId(null);
    setJobStatus(null);
    setIsProcessing(false);
    setProgress(null);
  }, []);

  return (
    <SolverContext.Provider
      value={{
        jobId,
        jobStatus,
        isProcessing,
        progress,
        setJobId,
        setJobStatus,
        setProcessing: setIsProcessing,
        setProgress,
        clearState,
      }}
    >
      {children}
    </SolverContext.Provider>
  );
}

export function useSolver() {
  const context = useContext(SolverContext);
  if (context === undefined) {
    throw new Error('useSolver must be used within a SolverProvider');
  }
  return context;
}



