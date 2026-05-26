import { ChatMessage } from '../types';
import QueryMetadata from './QueryMetadata';
import QueryDisplay from './QueryDisplay';

interface MessageProps {
  message: ChatMessage;
}

// Helper function to extract records from message content
function extractRecords(content: string): any[] | null {
  try {
    // Look for JSON array in the content
    const jsonMatch = content.match(/\[[\s\S]*\]/);
    if (!jsonMatch) {
      return null;
    }
    
    const records = JSON.parse(jsonMatch[0]);
    
    // Validate that we have a non-empty array of objects
    if (!Array.isArray(records)) {
      return null;
    }
    
    // Handle empty arrays
    if (records.length === 0) {
      return null;
    }
    
    // Validate that first element is an object (not primitive)
    if (typeof records[0] !== 'object' || records[0] === null) {
      return null;
    }
    
    return records;
  } catch (e) {
    // JSON parsing failed - malformed JSON
    console.warn('Failed to parse records from message content:', e);
    return null;
  }
}

// Component to display records in a table
function DataTable({ records }: { records: any[] }) {
  if (!records || records.length === 0) return null;
  
  const columns = Object.keys(records[0]);
  
  return (
    <div className="records-table-container">
      <table className="records-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col}>{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {records.map((row, idx) => (
            <tr key={idx}>
              {columns.map((col) => (
                <td key={col}>
                  {typeof row[col] === 'object' 
                    ? JSON.stringify(row[col]) 
                    : String(row[col] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="records-table-footer">
        Showing {records.length} record{records.length !== 1 ? 's' : ''}
      </div>
    </div>
  );
}

export default function Message({ message }: MessageProps) {
  const isUser = message.sender === 'user';
  
  // Use records from message if available, otherwise try to extract from content
  const records = message.records || (!isUser ? extractRecords(message.content) : null);
  
  // Extract summary text (everything before the records if extracted from content)
  let summaryText = message.content;
  if (!message.records && records) {
    // Only trim if we extracted records from content
    const jsonMatch = message.content.match(/\[[\s\S]*\]/);
    if (jsonMatch) {
      summaryText = message.content.substring(0, jsonMatch.index).trim();
    }
  }
  
  return (
    <div
      className={`message ${isUser ? 'message-user' : 'message-agent'}`}
      data-testid={`message-${message.id}`}
    >
      <div className="message-header">
        <span className="message-sender">
          {isUser ? 'You' : 'AI Agent'}
        </span>
        <span className="message-timestamp">
          {new Date(message.timestamp).toLocaleTimeString()}
        </span>
      </div>
      
      {summaryText && (
        <div className="message-content">
          {summaryText}
        </div>
      )}
      
      {records && <DataTable records={records} />}
      
      {message.queryInfo && (
        <QueryDisplay
          naturalLanguageQuery={message.queryInfo.naturalLanguageQuery}
          generatedQuery={message.queryInfo.generatedQuery}
          queryType={message.queryInfo.queryType}
        />
      )}
      
      {message.metadata && <QueryMetadata metadata={message.metadata} />}
    </div>
  );
}
