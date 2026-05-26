import { useState } from 'react';

interface QueryInputProps {
  onSendQuery: (query: string) => void;
  isConnected: boolean;
  isLoading: boolean;
}

export default function QueryInput({ onSendQuery, isConnected, isLoading }: QueryInputProps) {
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSendQuery(query.trim());
      setQuery('');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="query-input-form">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={
          !isConnected 
            ? 'Connecting...' 
            : isLoading 
              ? 'Processing query...'
              : 'Enter your query (e.g., "Show me all users")'
        }
        disabled={!isConnected || isLoading}
        className="query-input"
      />
      <button 
        type="submit" 
        disabled={!isConnected || isLoading || !query.trim()}
        className="query-submit-btn"
      >
        {isLoading ? 'Processing...' : 'Send Query'}
      </button>
    </form>
  );
}
