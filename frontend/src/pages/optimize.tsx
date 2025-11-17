/**
 * Portfolio optimization page.
 */
import Head from 'next/head';
import OptimizationForm from '../components/forms/OptimizationForm';

export default function OptimizePage() {
  return (
    <>
      <Head>
        <title>Optimize Portfolio - Portfolio Optimizer</title>
      </Head>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Portfolio Optimization</h1>
        <OptimizationForm />
      </div>
    </>
  );
}

