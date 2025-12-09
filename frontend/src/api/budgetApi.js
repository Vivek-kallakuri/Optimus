/**
 * Budget API functions.
 */
import client from './client';

export const budgetApi = {
  /**
   * Get current budget summary
   */
  getSummary: async (month = null) => {
    const params = month ? { month } : {};
    const response = await client.get('/budget/summary', { params });
    return response.data;
  },

  /**
   * Set budget for current month
   */
  setBudget: async (amount, month = null) => {
    const response = await client.post('/budget/set', { amount, month });
    return response.data;
  },

  /**
   * Add to existing budget
   */
  addToBudget: async (amount, reason = null) => {
    const response = await client.post('/budget/add', { amount, reason });
    return response.data;
  },

  /**
   * Get list of expenses
   */
  getExpensesList: async (month = null, category = null, limit = 50) => {
    const params = { limit };
    if (month) params.month = month;
    if (category) params.category = category;
    
    const response = await client.get('/budget/expenses/list', { params });
    return response.data;
  },
};