/**
 * Budget summary widget showing totals and spending breakdown.
 */
import { useEffect, useState } from 'react';
import { budgetApi } from '../api/budgetApi';

export default function BudgetSummary({ refreshTrigger }) {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadSummary = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await budgetApi.getSummary();
      setSummary(data);
    } catch (err) {
      setError('Failed to load budget');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSummary();
  }, [refreshTrigger]);

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-3/4 mb-4"></div>
          <div className="h-8 bg-gray-200 rounded w-1/2"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 rounded-lg shadow p-6">
        <p className="text-red-600">{error}</p>
      </div>
    );
  }

  const percentSpent = summary.total_budget > 0
    ? (summary.total_spent / summary.total_budget) * 100
    : 0;

  const getStatusColor = () => {
    if (percentSpent > 90) return 'text-red-600';
    if (percentSpent > 75) return 'text-yellow-600';
    return 'text-green-600';
  };

  return (
    <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-xl p-6 border border-gray-100 hover:shadow-2xl transition-shadow duration-300">
      <div className="flex justify-between items-start mb-4">
        <h2 className="text-xl font-bold text-gray-800 flex items-center gap-2">
          <span className="text-2xl">💰</span>
          Budget
        </h2>
        <span className="text-sm font-medium text-gray-500 bg-gray-100 px-3 py-1 rounded-full">{summary.month}</span>
      </div>

      <div className="space-y-4">
        {/* Total Budget */}
        <div>
          <p className="text-sm text-gray-600">Total Budget</p>
          <p className="text-2xl font-bold text-gray-800">
            ${summary.total_budget.toFixed(2)}
          </p>
        </div>

        {/* Spent */}
        <div>
          <p className="text-sm text-gray-600">Spent</p>
          <p className="text-lg font-semibold text-gray-700">
            ${summary.total_spent.toFixed(2)}
            <span className="text-sm text-gray-500 ml-2">
              ({percentSpent.toFixed(0)}%)
            </span>
          </p>
        </div>

        {/* Remaining */}
        <div>
          <p className="text-sm text-gray-600">Remaining</p>
          <p className={`text-lg font-semibold ${getStatusColor()}`}>
            ${summary.remaining.toFixed(2)}
          </p>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-gray-200 rounded-full h-2.5">
          <div
            className={`h-2.5 rounded-full ${
              percentSpent > 90
                ? 'bg-red-600'
                : percentSpent > 75
                ? 'bg-yellow-500'
                : 'bg-green-600'
            }`}
            style={{ width: `${Math.min(percentSpent, 100)}%` }}
          ></div>
        </div>

        {/* Categories */}
        {summary.top_categories.length > 0 && (
          <div className="mt-6 pt-4 border-t border-gray-200">
            <p className="text-sm font-medium text-gray-700 mb-2">Top Categories</p>
            <div className="space-y-2">
              {summary.top_categories.slice(0, 5).map((cat, idx) => (
                <div key={idx} className="flex justify-between text-sm">
                  <span className="text-gray-600 capitalize">{cat.category}</span>
                  <span className="font-medium text-gray-800">
                    ${cat.amount.toFixed(2)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Expense Count */}
        <div className="pt-2 text-xs text-gray-500">
          {summary.expense_count} transactions this month
        </div>
      </div>
    </div>
  );
}