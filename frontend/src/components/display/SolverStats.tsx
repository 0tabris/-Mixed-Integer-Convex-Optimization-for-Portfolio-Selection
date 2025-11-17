/**
 * Solver statistics display component.
 */
'use client';

import React from 'react';
import Card from '../layout/Card';
import type { SolverStats as SolverStatsType } from '../../types/api';

interface SolverStatsProps {
  stats?: SolverStatsType;
}

export default function SolverStats({ stats }: SolverStatsProps) {
  if (!stats) {
    return (
      <Card title="Solver Statistics">
        <p className="text-gray-500">No statistics available</p>
      </Card>
    );
  }

  return (
    <Card title="Solver Statistics">
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <div>
          <div className="text-sm text-gray-600">Nodes Explored</div>
          <div className="text-2xl font-bold text-gray-900">
            {stats.nodes_explored.toLocaleString()}
          </div>
        </div>
        <div>
          <div className="text-sm text-gray-600">Nodes Pruned</div>
          <div className="text-2xl font-bold text-gray-900">
            {stats.nodes_pruned.toLocaleString()}
          </div>
        </div>
        <div>
          <div className="text-sm text-gray-600">Time Elapsed</div>
          <div className="text-2xl font-bold text-gray-900">
            {stats.time_elapsed.toFixed(2)}s
          </div>
        </div>
        {stats.optimality_gap !== undefined && (
          <div>
            <div className="text-sm text-gray-600">Optimality Gap</div>
            <div className="text-2xl font-bold text-gray-900">
              {stats.optimality_gap.toFixed(2)}%
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}



