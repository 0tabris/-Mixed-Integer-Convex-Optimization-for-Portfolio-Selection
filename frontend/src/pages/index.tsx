import Head from 'next/head';
import Link from 'next/link';
import Card from '../components/layout/Card';
import Button from '../components/ui/Button';

export default function Home() {
  return (
    <>
      <Head>
        <title>Portfolio Optimization</title>
        <meta name="description" content="Mixed-Integer Convex Optimization for Portfolio Selection" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Portfolio Optimization
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Mixed-Integer Convex Optimization for Portfolio Selection with Real-World Constraints
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <Card title="Optimize Portfolio">
            <p className="text-gray-600 mb-4">
              Optimize your portfolio with cardinality constraints, transaction costs, and sector limits.
            </p>
            <Link href="/optimize">
              <Button className="w-full">Get Started</Button>
            </Link>
          </Card>

          <Card title="View Results">
            <p className="text-gray-600 mb-4">
              Analyze optimization results, view portfolio weights, and compare with heuristics.
            </p>
            <Link href="/results">
              <Button variant="secondary" className="w-full">View Results</Button>
            </Link>
          </Card>

          <Card title="Benchmarks">
            <p className="text-gray-600 mb-4">
              Compare solver performance and benchmark against commercial solvers.
            </p>
            <Link href="/benchmarks">
              <Button variant="secondary" className="w-full">View Benchmarks</Button>
            </Link>
          </Card>
        </div>

        <Card title="Features">
          <ul className="space-y-2 text-gray-700">
            <li className="flex items-start">
              <span className="text-primary-600 mr-2">✓</span>
              <span>Mixed-integer quadratic programming (MIQP)</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary-600 mr-2">✓</span>
              <span>Cardinality constraints and minimum lot sizes</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary-600 mr-2">✓</span>
              <span>Transaction costs (fixed and proportional)</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary-600 mr-2">✓</span>
              <span>Sector constraints and regulatory limits</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary-600 mr-2">✓</span>
              <span>Robust optimization with uncertainty sets</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary-600 mr-2">✓</span>
              <span>Scalable to 1000+ assets</span>
            </li>
          </ul>
        </Card>
      </div>
    </>
  );
}

