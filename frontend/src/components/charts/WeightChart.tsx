/**
 * Weight chart component using Recharts.
 */
'use client';

import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '../layout/Card';

interface WeightChartProps {
  weights: number[];
  assets?: string[];
  maxDisplay?: number;
}

export default function WeightChart({
  weights,
  assets,
  maxDisplay = 20,
}: WeightChartProps) {
  if (!weights || weights.length === 0) {
    return (
      <Card title="Portfolio Weights Chart">
        <p className="text-gray-500">No data available</p>
      </Card>
    );
  }

  // Prepare data
  const data = weights
    .map((weight, index) => ({
      asset: assets?.[index] || `Asset ${index + 1}`,
      weight: weight * 100,
    }))
    .filter((item) => item.weight > 0.01)
    .sort((a, b) => b.weight - a.weight)
    .slice(0, maxDisplay);

  return (
    <Card title="Portfolio Weights Chart">
      <ResponsiveContainer width="100%" height={400}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="asset"
            angle={-45}
            textAnchor="end"
            height={100}
            interval={0}
          />
          <YAxis label={{ value: 'Weight (%)', angle: -90, position: 'insideLeft' }} />
          <Tooltip formatter={(value: number) => `${value.toFixed(2)}%`} />
          <Legend />
          <Bar dataKey="weight" fill="#0ea5e9" name="Weight (%)" />
        </BarChart>
      </ResponsiveContainer>
    </Card>
  );
}



