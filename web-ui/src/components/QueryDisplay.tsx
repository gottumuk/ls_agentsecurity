import { useEffect, useRef } from 'react';

interface QueryDisplayProps {
  naturalLanguageQuery: string;
  generatedQuery: string;
  queryType: 'sql' | 'dynamodb';
}

export default function QueryDisplay({ 
  naturalLanguageQuery, 
  generatedQuery, 
  queryType 
}: QueryDisplayProps) {
  const codeRef = useRef<HTMLElement>(null);

  useEffect(() => {
    // Dynamically import Prism only in browser environment
    if (typeof window !== 'undefined' && codeRef.current) {
      import('prismjs').then((Prism) => {
        // Import language components
        // @ts-ignore - Prism language components don't have type definitions
        import('prismjs/components/prism-sql');
        // @ts-ignore - Prism language components don't have type definitions
        import('prismjs/components/prism-json');
        
        // Highlight the code element
        if (Prism.default && Prism.default.highlightElement) {
          Prism.default.highlightElement(codeRef.current!);
        }
      }).catch((error) => {
        console.warn('Failed to load Prism.js:', error);
      });
    }
  }, [generatedQuery]);

  // Format SQL query with proper indentation
  const formatSQL = (sql: string): string => {
    // Basic SQL formatting
    return sql
      .replace(/\bSELECT\b/gi, '\nSELECT')
      .replace(/\bFROM\b/gi, '\nFROM')
      .replace(/\bWHERE\b/gi, '\nWHERE')
      .replace(/\bAND\b/gi, '\n  AND')
      .replace(/\bOR\b/gi, '\n  OR')
      .replace(/\bORDER BY\b/gi, '\nORDER BY')
      .replace(/\bGROUP BY\b/gi, '\nGROUP BY')
      .replace(/\bLIMIT\b/gi, '\nLIMIT')
      .replace(/\bJOIN\b/gi, '\nJOIN')
      .replace(/\bLEFT JOIN\b/gi, '\nLEFT JOIN')
      .replace(/\bRIGHT JOIN\b/gi, '\nRIGHT JOIN')
      .replace(/\bINNER JOIN\b/gi, '\nINNER JOIN')
      .trim();
  };

  // Format DynamoDB query as JSON with indentation
  const formatDynamoDB = (query: string): string => {
    try {
      // If it's already a JSON string, parse and re-stringify with indentation
      const parsed = typeof query === 'string' ? JSON.parse(query) : query;
      return JSON.stringify(parsed, null, 2);
    } catch {
      // If parsing fails, try to format as-is
      return query;
    }
  };

  const formattedQuery = queryType === 'sql' 
    ? formatSQL(generatedQuery) 
    : formatDynamoDB(generatedQuery);

  const language = queryType === 'sql' ? 'sql' : 'json';

  return (
    <div className="query-display" data-testid="query-display">
      <div className="query-section">
        <h3 className="query-section-title">Natural Language Query</h3>
        <div className="natural-language-query" data-testid="natural-language-query">
          {naturalLanguageQuery}
        </div>
      </div>

      <div className="query-section">
        <h3 className="query-section-title">
          Generated {queryType === 'sql' ? 'SQL' : 'DynamoDB'} Query
        </h3>
        <div className="generated-query-container">
          <pre className="generated-query">
            <code 
              ref={codeRef}
              className={`language-${language}`}
              data-testid="generated-query"
            >
              {formattedQuery}
            </code>
          </pre>
        </div>
      </div>
    </div>
  );
}
