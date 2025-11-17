/**
 * Solver progress indicator component.
 */
'use client';

import React from 'react';
import Card from '../layout/Card';

interface SolverProgressProps {
  status: string;
  progress?: number;
  message?: string;
}

export default function SolverProgress({ status, progress, message }: SolverProgressProps) {
  const getStatusColor = () => {
    switch (status) {
      case 'processing':
        return 'text-blue-600';
      case 'completed':
        return 'text-green-600';
      case 'failed':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  return (
    <Card title="Solver Status">
      <div className="space-y-4">
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className={`text-sm font-medium ${getStatusColor()}`}>
              {status.charAt(0).toUpperCase() + status.slice(1)}
            </span>
            {progress !== undefined && (
              <span className="text-sm text-gray-600">{progress}%</span>
            )}
          </div>
          {progress !== undefined && (
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          )}
        </div>
        {message && <p className="text-sm text-gray-600">{message}</p>}
      </div>
    </Card>
  );
}



