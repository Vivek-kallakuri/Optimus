/**
 * Main journal input and history pane.
 */
import { useState, useRef, useEffect } from 'react';
import { journalApi } from '../api/journalApi';
import VoiceInput from './VoiceInput';
import WakeWordVoice from './WakeWordVoice';

export default function JournalPane({ onEntryCreated }) {
  const [inputText, setInputText] = useState('');
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const textareaRef = useRef(null);
  const entriesEndRef = useRef(null);

  const scrollToBottom = () => {
    entriesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadRecentEntries = async () => {
    try {
      const data = await journalApi.getHistory(10);
      setEntries(data);
    } catch (err) {
      console.error('Failed to load entries:', err);
    }
  };

  useEffect(() => {
    loadRecentEntries();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [entries]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!inputText.trim() || loading) return;

    try {
      setLoading(true);
      setError(null);

      const result = await journalApi.addExpenseViaJournal(inputText);
      
      // Add to entries list
      setEntries([...entries, result]);
      
      // Clear input
      setInputText('');
      
      // Notify parent to refresh budget
      onEntryCreated();
      
      // Focus back on textarea
      textareaRef.current?.focus();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create entry');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleVoiceTranscript = (transcript) => {
    setInputText(transcript);
    // Auto-submit after voice input
    setTimeout(() => {
      if (transcript.trim()) {
        handleSubmit({ preventDefault: () => {} });
      }
    }, 500);
  };

  const handleWakeWordCommand = (command) => {
    // When wake word is detected, auto-submit the command
    setInputText(command);
    setTimeout(() => {
      if (command.trim()) {
        handleSubmit({ preventDefault: () => {} });
      }
    }, 300);
  };

  const formatTime = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    });
  };

  return (
    <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-xl flex flex-col h-full border border-gray-100 overflow-hidden">
      {/* Header */}
      <div className="p-6 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-purple-50">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <span className="text-2xl">📝</span>
          Journal
        </h2>
        <p className="text-sm text-white mt-1">Talk to me about your day...</p>
      </div>

      {/* Entries */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {entries.length === 0 ? (
          <div className="text-center text-white py-8">
            <p>No entries yet. Start journaling!</p>
          </div>
        ) : (
          entries.map((entry) => (
            <div key={entry.id} className="space-y-2">
              {/* User message */}
              <div className="flex justify-end">
                <div className="bg-gray-300 text-white rounded-lg px-4 py-2 max-w-md">
                  <p className="text-sm">{entry.raw_text}</p>
                  <p className="text-xs text-white mt-1">
                    {formatTime(entry.created_at)}
                  </p>
                </div>
              </div>
              
              {/* Assistant response */}
              <div className="flex justify-start">
                <div className="bg-gray-300 text-white rounded-lg px-4 py-2 max-w-md">
                  <p className="text-sm font-medium text-white mb-1">
                    {entry.interpretation}
                  </p>
                  {entry.budget_snapshot && (
                    <p className="text-xs text-white">
                      Remaining: ${entry.budget_snapshot.remaining.toFixed(2)}
                    </p>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
        <div ref={entriesEndRef} />
      </div>

      {/* Error message */}
      {error && (
        <div className="mx-4 mb-2 p-3 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-600">{error}</p>
        </div>
      )}

      {/* Input */}
      <form onSubmit={handleSubmit} className="p-4 border-t border-gray-200 bg-gray-50">
        <div className="flex gap-3">
          <textarea
            ref={textareaRef}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
            placeholder="Type or speak your entry..."
            className="flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none shadow-sm"
            rows="3"
            disabled={loading}
          />
          <div className="flex flex-col gap-2">
            {/* Wake Word Voice Assistant */}
            <WakeWordVoice 
              onCommand={handleWakeWordCommand}
              disabled={loading}
            />
            
            {/* Regular Voice Input */}
            <VoiceInput 
              onTranscript={handleVoiceTranscript}
              disabled={loading}
            />
            
            {/* Send Button */}
            <button
              type="submit"
              disabled={!inputText.trim() || loading}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium shadow-sm hover:shadow-md"
              title="Send message"
            >
              {loading ? (
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
              ) : (
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
                </svg>
              )}
            </button>
          </div>
        </div>
        <p className="text-xs text-gray-500 mt-2">
          Press Enter to send, Shift+Enter for new line • 🎤 Click to use wake word (Jarvis/TARS/Bujji) or regular voice
        </p>
      </form>
    </div>
  );
}