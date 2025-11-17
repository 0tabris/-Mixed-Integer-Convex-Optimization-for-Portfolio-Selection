/**
 * Constraint form component.
 */
'use client';

import React from 'react';
import Input from '../ui/Input';
import Card from '../layout/Card';
import type { ConstraintsConfig } from '../../types/api';

interface ConstraintFormProps {
  constraints: ConstraintsConfig;
  onChange: (constraints: ConstraintsConfig) => void;
  nAssets: number;
}

export default function ConstraintForm({
  constraints,
  onChange,
  nAssets,
}: ConstraintFormProps) {
  const updateConstraint = (key: keyof ConstraintsConfig, value: any) => {
    onChange({
      ...constraints,
      [key]: value,
    });
  };

  return (
    <div className="space-y-6">
      <Card title="Basic Constraints">
        <div className="space-y-4">
          <Input
            label="Cardinality (Max Assets)"
            type="number"
            min="1"
            max={nAssets}
            value={constraints.cardinality || nAssets}
            onChange={(e) =>
              updateConstraint('cardinality', parseInt(e.target.value) || nAssets)
            }
          />

          <Input
            label="Return Target (%)"
            type="number"
            step="0.1"
            value={constraints.return_target ? constraints.return_target * 100 : ''}
            onChange={(e) =>
              updateConstraint('return_target', parseFloat(e.target.value) / 100 || undefined)
            }
          />
        </div>
      </Card>

      <Card title="Transaction Costs">
        <div className="space-y-4">
          <Input
            label="Fixed Cost (%)"
            type="number"
            step="0.01"
            value={
              constraints.transaction_costs?.fixed
                ? (typeof constraints.transaction_costs.fixed === 'number'
                    ? constraints.transaction_costs.fixed * 100
                    : '')
                : ''
            }
            onChange={(e) =>
              updateConstraint('transaction_costs', {
                ...constraints.transaction_costs,
                fixed: parseFloat(e.target.value) / 100 || undefined,
              })
            }
          />

          <Input
            label="Proportional Cost (%)"
            type="number"
            step="0.01"
            value={
              constraints.transaction_costs?.proportional
                ? (typeof constraints.transaction_costs.proportional === 'number'
                    ? constraints.transaction_costs.proportional * 100
                    : '')
                : ''
            }
            onChange={(e) =>
              updateConstraint('transaction_costs', {
                ...constraints.transaction_costs,
                proportional: parseFloat(e.target.value) / 100 || undefined,
              })
            }
          />
        </div>
      </Card>

      <Card title="Regulatory Constraints">
        <div className="space-y-4">
          <div className="flex items-center">
            <input
              type="checkbox"
              checked={constraints.regulatory?.long_only ?? true}
              onChange={(e) =>
                updateConstraint('regulatory', {
                  ...constraints.regulatory,
                  long_only: e.target.checked,
                })
              }
              className="mr-2 h-4 w-4 text-primary-600"
            />
            <label className="text-sm font-medium text-gray-700">Long-Only Portfolio</label>
          </div>

          <Input
            label="Max Weight per Asset (%)"
            type="number"
            step="1"
            min="1"
            max="100"
            value={
              constraints.regulatory?.max_weight
                ? constraints.regulatory.max_weight * 100
                : ''
            }
            onChange={(e) =>
              updateConstraint('regulatory', {
                ...constraints.regulatory,
                max_weight: parseFloat(e.target.value) / 100 || undefined,
              })
            }
          />

          <Input
            label="Leverage Limit"
            type="number"
            step="0.1"
            min="0"
            value={constraints.regulatory?.leverage_limit || ''}
            onChange={(e) =>
              updateConstraint('regulatory', {
                ...constraints.regulatory,
                leverage_limit: parseFloat(e.target.value) || undefined,
              })
            }
          />
        </div>
      </Card>
    </div>
  );
}



