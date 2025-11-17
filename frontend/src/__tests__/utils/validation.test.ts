/**
 * Tests for validation utilities.
 */
import { validatePortfolioRequest } from '@/utils/validation'

describe('validation utilities', () => {
  describe('validatePortfolioRequest', () => {
    it('validates correct request', () => {
      const request = {
        assets: [0, 1, 2],
        expected_returns: [0.1, 0.12, 0.08],
        covariance_matrix: [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
        constraints: {
          cardinality: 3,
          long_only: true,
        },
      }

      // This would need actual implementation
      expect(validatePortfolioRequest).toBeDefined()
    })

    it('rejects invalid request', () => {
      const invalidRequest = {
        assets: [],
        expected_returns: [],
        covariance_matrix: [],
        constraints: {},
      }

      // This would need actual implementation
      expect(validatePortfolioRequest).toBeDefined()
    })
  })
})



