/**
 * Custom App component for Next.js.
 */
import type { AppProps } from 'next/app';
import { PortfolioProvider } from '../context/PortfolioContext';
import { SolverProvider } from '../context/SolverContext';
import { DataProvider } from '../context/DataContext';
import Header from '../components/layout/Header';
import '../styles/globals.css';

export default function App({ Component, pageProps }: AppProps) {
  return (
    <PortfolioProvider>
      <SolverProvider>
        <DataProvider>
          <div className="min-h-screen bg-gray-50">
            <Header />
            <main>
              <Component {...pageProps} />
            </main>
          </div>
        </DataProvider>
      </SolverProvider>
    </PortfolioProvider>
  );
}
