/**
 * Optimality gap trajectory chart.
 */
'use client';

import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '../layout/Card';

interface GapTrajectoryChartProps {
  data?: Array<{ time: number; gap: number }>;
}

export default function GapTrajectoryChart({ data }: GapTrajectoryChartProps) {
  if (!data || data.length === 0) {
    return (
      <Card title="Optimality Gap Trajectory">
        <p className="text-gray-500">No gap data available</p>
      </Card>
    );
  }

  return (
    <Card title="Optimality Gap Trajectory">
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" label={{ value: 'Time (s)', position: 'insideBottom', offset: -5 }} />
          <YAxis label={{ value: 'Gap (%)', angle: -90, position: 'insideLeft' }} />
          <Tooltip formatter={(value: number) => `${value.toFixed(2)}%`} />
          <Legend />
          <Line
            type="monotone"
            dataKey="gap"
            stroke="#0ea5e9"
            strokeWidth={2}
            name="Optimality Gap (%)"
          />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  );
}



