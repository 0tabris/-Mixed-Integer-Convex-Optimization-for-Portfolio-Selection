/**
 * Tests for portfolio service.
 */
import { portfolioService } from '@/services/portfolioService'
import axios from 'axios'

jest.mock('axios')
const mockedAxios = axios as jest.Mocked<typeof axios>

describe('portfolioService', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('optimizes portfolio successfully', async () => {
    const mockResponse = {
      data: {
        status: 'optimal',
        solution: [0.2, 0.3, 0.5],
        objective_value: 0.05,
      },
    }

    mockedAxios.post.mockResolvedValue(mockResponse)

    const request = {
      assets: [0, 1, 2],
      expected_returns: [0.1, 0.12, 0.08],
      covariance_matrix: [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
      constraints: {
        cardinality: 3,
        long_only: true,
      },
    }

    const result = await portfolioService.optimizePortfolio(request)

    expect(result.status).toBe('optimal')
    expect(result.solution).toBeDefined()
    expect(mockedAxios.post).toHaveBeenCalledWith(
      expect.stringContaining('/api/portfolio/optimize'),
      request
    )
  })

  it('handles optimization errors', async () => {
    mockedAxios.post.mockRejectedValue(new Error('Network error'))

    const request = {
      assets: [0, 1, 2],
      expected_returns: [0.1, 0.12, 0.08],
      covariance_matrix: [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
      constraints: {},
    }

    await expect(portfolioService.optimizePortfolio(request)).rejects.toThrow()
  })
})



