/**
 * Benchmarks page.
 */
import Head from 'next/head';
import Card from '../components/layout/Card';

export default function BenchmarksPage() {
  return (
    <>
      <Head>
        <title>Benchmarks - Portfolio Optimizer</title>
      </Head>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Solver Benchmarks</h1>
        <Card title="Benchmark Results">
          <p className="text-gray-600">
            Benchmark comparison will be implemented here.
          </p>
        </Card>
      </div>
    </>
  );
}



