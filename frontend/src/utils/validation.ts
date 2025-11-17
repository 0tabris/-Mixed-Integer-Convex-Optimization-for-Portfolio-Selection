/**
 * Form validation schemas using Zod.
 */
import { z } from 'zod';

/**
 * Risk model validation schema.
 */
export const riskModelSchema = z.object({
  type: z.enum(['covariance', 'factor']),
  covariance: z.array(z.array(z.number())).optional(),
  factor: z.array(z.array(z.number())).optional(),
  diagonal: z.array(z.number()).optional(),
}).refine((data) => {
  if (data.type === 'covariance') {
    return data.covariance !== undefined;
  } else {
    return data.factor !== undefined && data.diagonal !== undefined;
  }
}, {
  message: 'Risk model must have appropriate fields for selected type',
});

/**
 * Transaction costs validation schema.
 */
export const transactionCostsSchema = z.object({
  fixed: z.union([z.number(), z.array(z.number())]).optional(),
  proportional: z.union([z.number(), z.array(z.number())]).optional(),
  initial_weights: z.array(z.number()).optional(),
});

/**
 * Sector constraints validation schema.
 */
export const sectorSchema = z.object({
  mapping: z.record(z.string(), z.array(z.number())),
  caps: z.record(z.string(), z.number()).optional(),
  floors: z.record(z.string(), z.number()).optional(),
});

/**
 * Regulatory constraints validation schema.
 */
export const regulatorySchema = z.object({
  max_weight: z.number().min(0).max(1).optional(),
  long_only: z.boolean().default(true),
  leverage_limit: z.number().min(0).optional(),
  esg_scores: z.array(z.number()).optional(),
  esg_threshold: z.number().optional(),
});

/**
 * Constraints validation schema.
 */
export const constraintsSchema = z.object({
  cardinality: z.number().int().positive().optional(),
  return_target: z.number().optional(),
  big_m: z.number().positive().default(1.0),
  cost_multiplier: z.number().min(0).default(0.0),
  transaction_costs: transactionCostsSchema.optional(),
  sector: sectorSchema.optional(),
  regulatory: regulatorySchema.optional(),
});

/**
 * Portfolio optimization request validation schema.
 */
export const portfolioOptimizationRequestSchema = z.object({
  expected_returns: z.array(z.number()).min(1, 'At least one asset required'),
  risk_model: riskModelSchema,
  constraints: constraintsSchema,
  solver_options: z.record(z.any()).optional(),
  use_heuristics: z.boolean().default(true),
});

/**
 * Validate portfolio optimization request.
 */
export function validatePortfolioRequest(
  request: unknown
): { valid: boolean; errors?: z.ZodError } {
  try {
    portfolioOptimizationRequestSchema.parse(request);
    return { valid: true };
  } catch (error) {
    if (error instanceof z.ZodError) {
      return { valid: false, errors: error };
    }
    return { valid: false };
  }
}

/**
 * Format validation errors for display.
 */
export function formatValidationErrors(error: z.ZodError): Record<string, string> {
  const errors: Record<string, string> = {};

  error.errors.forEach((err) => {
    const path = err.path.join('.');
    errors[path] = err.message;
  });

  return errors;
}



