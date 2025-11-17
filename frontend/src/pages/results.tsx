/**
 * Results visualization page.
 */
import Head from 'next/head';
import { usePortfolio } from '../context/PortfolioContext';
import PortfolioWeights from '../components/display/PortfolioWeights';
import AssetList from '../components/display/AssetList';
import SolverStats from '../components/display/SolverStats';
import WeightChart from '../components/charts/WeightChart';
import Card from '../components/layout/Card';

export default function ResultsPage() {
  const { response } = usePortfolio();

  if (!response || !response.solution) {
    return (
      <>
        <Head>
          <title>Results - Portfolio Optimizer</title>
        </Head>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-6">Optimization Results</h1>
          <Card title="No Results">
            <p className="text-gray-600">
              No optimization results available. Please run an optimization first.
            </p>
          </Card>
        </div>
      </>
    );
  }

  const { solution } = response;

  return (
    <>
      <Head>
        <title>Results - Portfolio Optimizer</title>
      </Head>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Optimization Results</h1>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <Card title="Solution Status">
            <div className="space-y-2">
              <div>
                <span className="text-sm text-gray-600">Status:</span>
                <span className="ml-2 font-semibold">{solution.status}</span>
              </div>
              {solution.objective_value !== undefined && (
                <div>
                  <span className="text-sm text-gray-600">Objective Value (Risk):</span>
                  <span className="ml-2 font-semibold">
                    {solution.objective_value.toFixed(6)}
                  </span>
                </div>
              )}
            </div>
          </Card>

          <SolverStats stats={solution.stats} />
        </div>

        {solution.weights && (
          <>
            <div className="mb-6">
              <WeightChart weights={solution.weights} />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <PortfolioWeights weights={solution.weights} />
              {solution.selection && (
                <AssetList
                  selection={solution.selection}
                  weights={solution.weights}
                />
              )}
            </div>
          </>
        )}

        {response.heuristic_solution && (
          <div className="mt-6">
            <Card title="Best Heuristic Solution">
              <div className="space-y-2">
                <div>
                  <span className="text-sm text-gray-600">Method:</span>
                  <span className="ml-2 font-semibold">
                    {response.heuristic_solution.method}
                  </span>
                </div>
                <div>
                  <span className="text-sm text-gray-600">Objective Value:</span>
                  <span className="ml-2 font-semibold">
                    {response.heuristic_solution.objective_value.toFixed(6)}
                  </span>
                </div>
              </div>
            </Card>
          </div>
        )}
      </div>
    </>
  );
}

