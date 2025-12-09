/**
 * Journal API functions.
 */
import client from './client';

export const journalApi = {
  /**
   * Add expense via natural language journal entry
   */
  addExpenseViaJournal: async (text) => {
    const response = await client.post('/expenses/add-via-journal', { text });
    return response.data;
  },

  /**
   * Get journal history
   */
  getHistory: async (limit = 50) => {
    const response = await client.get('/journal/history', {
      params: { limit }
    });
    return response.data;
  },

  /**
   * Get a specific journal entry by ID
   */
  getEntryById: async (id) => {
    const response = await client.get(`/journal/history/${id}`);
    return response.data;
  },
};