/**
 * Main application component.
 */
import { useState } from 'react';
import JournalPane from './components/JournalPane';
import BudgetSummary from './components/BudgetSummary';
import ExpenseList from './components/ExpenseList';

function App() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleEntryCreated = () => {
    // Trigger refresh of budget and expenses
    setRefreshTrigger(prev => prev + 1);
  };

  return (
    // Dark-mode background + global text color
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-50">
      {/* Header */}
      <header className="bg-slate-900/90 backdrop-blur-md shadow-lg border-b border-slate-800 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-5 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-cyan-500 rounded-xl flex items-center justify-center shadow-lg">
              <svg
                className="w-6 h-6 text-slate-950"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
            </div>
            <div>
              <h1 className="text-2xl font-bold">
                Personal Finance Journal
              </h1>
              <p className="text-sm text-slate-400">
                Your AI companion for money and life
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content fills space between header and footer */}
      <main className="flex-1">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 h-full">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-full">
            {/* Left: Journal (Chatbox area) */}
            <div className="lg:col-span-2 flex flex-col min-h-0">
              <JournalPane onEntryCreated={handleEntryCreated} />
            </div>

            {/* Right: Budget & Expenses */}
            <div className="space-y-6 flex flex-col min-h-0">
              {/* Budget summary card */}
              <BudgetSummary refreshTrigger={refreshTrigger} />

              {/* Expense list card fills remaining height */}
              <div className="flex-1 min-h-0">
                <ExpenseList refreshTrigger={refreshTrigger} />
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Footer fixed at bottom */}
      <footer className="bg-slate-900/90 text-slate-300 backdrop-blur-md border-t border-slate-800">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <p className="text-xs text-center">
            🔒 Local-first • 🔐 Private • 🤖 Powered by AI
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
