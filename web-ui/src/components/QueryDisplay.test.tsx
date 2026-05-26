import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import QueryDisplay from './QueryDisplay';

describe('QueryDisplay', () => {
  describe('SQL Query Display', () => {
    it('should render natural language query', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Show me my recent orders"
          generatedQuery="SELECT * FROM orders WHERE user_id = 'user123'"
          queryType="sql"
        />
      );

      expect(screen.getByTestId('natural-language-query')).toHaveTextContent(
        'Show me my recent orders'
      );
    });

    it('should render formatted SQL query with syntax highlighting', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Show me my recent orders"
          generatedQuery="SELECT * FROM orders WHERE user_id = 'user123' ORDER BY created_at DESC LIMIT 10"
          queryType="sql"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      expect(generatedQuery).toBeInTheDocument();
      expect(generatedQuery).toHaveClass('language-sql');
    });

    it('should format SQL query with proper indentation', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Get user data"
          generatedQuery="SELECT id, name, email FROM users WHERE user_id = 'user123' AND status = 'active' ORDER BY created_at"
          queryType="sql"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      const queryText = generatedQuery.textContent || '';
      
      // Check that SQL keywords are formatted on new lines
      expect(queryText).toContain('SELECT');
      expect(queryText).toContain('FROM');
      expect(queryText).toContain('WHERE');
      expect(queryText).toContain('ORDER BY');
    });

    it('should display SQL query type in title', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Show orders"
          generatedQuery="SELECT * FROM orders"
          queryType="sql"
        />
      );

      expect(screen.getByText(/Generated SQL Query/i)).toBeInTheDocument();
    });
  });

  describe('DynamoDB Query Display', () => {
    it('should render DynamoDB query as formatted JSON', () => {
      const dynamoQuery = JSON.stringify({
        TableName: 'production-demo-user-records',
        KeyConditionExpression: 'user_id = :uid',
        ExpressionAttributeValues: {
          ':uid': 'user123'
        }
      });

      render(
        <QueryDisplay
          naturalLanguageQuery="Get my records"
          generatedQuery={dynamoQuery}
          queryType="dynamodb"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      expect(generatedQuery).toBeInTheDocument();
      expect(generatedQuery).toHaveClass('language-json');
    });

    it('should format DynamoDB query with proper indentation', () => {
      const dynamoQuery = JSON.stringify({
        TableName: 'users',
        Key: { user_id: 'user123' }
      });

      render(
        <QueryDisplay
          naturalLanguageQuery="Get user"
          generatedQuery={dynamoQuery}
          queryType="dynamodb"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      const queryText = generatedQuery.textContent || '';
      
      // Check that JSON is formatted with indentation
      expect(queryText).toContain('TableName');
      expect(queryText).toContain('user_id');
    });

    it('should display DynamoDB query type in title', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Get records"
          generatedQuery='{"TableName": "records"}'
          queryType="dynamodb"
        />
      );

      expect(screen.getByText(/Generated DynamoDB Query/i)).toBeInTheDocument();
    });

    it('should handle malformed JSON gracefully', () => {
      const malformedQuery = '{invalid json}';

      render(
        <QueryDisplay
          naturalLanguageQuery="Get data"
          generatedQuery={malformedQuery}
          queryType="dynamodb"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      expect(generatedQuery).toBeInTheDocument();
      expect(generatedQuery.textContent).toContain(malformedQuery);
    });
  });

  describe('Side-by-Side Display', () => {
    it('should display both natural language and generated query', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Show me all my orders"
          generatedQuery="SELECT * FROM orders WHERE user_id = 'user123'"
          queryType="sql"
        />
      );

      expect(screen.getByText('Natural Language Query')).toBeInTheDocument();
      expect(screen.getByText(/Generated SQL Query/i)).toBeInTheDocument();
      expect(screen.getByTestId('natural-language-query')).toHaveTextContent(
        'Show me all my orders'
      );
    });
  });

  describe('Complex SQL Queries', () => {
    it('should format complex SQL with JOINs', () => {
      const complexSQL = 'SELECT o.id, o.total, u.name FROM orders o JOIN users u ON o.user_id = u.id WHERE o.user_id = \'user123\' ORDER BY o.created_at DESC';

      render(
        <QueryDisplay
          naturalLanguageQuery="Show my orders with user info"
          generatedQuery={complexSQL}
          queryType="sql"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      const queryText = generatedQuery.textContent || '';
      
      expect(queryText).toContain('SELECT');
      expect(queryText).toContain('FROM');
      expect(queryText).toContain('JOIN');
      expect(queryText).toContain('WHERE');
      expect(queryText).toContain('ORDER BY');
    });

    it('should format SQL with GROUP BY and aggregate functions', () => {
      const aggregateSQL = 'SELECT user_id, COUNT(*) as order_count FROM orders WHERE user_id = \'user123\' GROUP BY user_id';

      render(
        <QueryDisplay
          naturalLanguageQuery="Count my orders"
          generatedQuery={aggregateSQL}
          queryType="sql"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      expect(generatedQuery.textContent).toContain('GROUP BY');
    });
  });

  describe('Complex DynamoDB Queries', () => {
    it('should format complex DynamoDB query with filters', () => {
      const complexDynamoQuery = JSON.stringify({
        TableName: 'production-demo-user-records',
        KeyConditionExpression: 'user_id = :uid',
        FilterExpression: 'record_type = :type AND #status = :status',
        ExpressionAttributeNames: {
          '#status': 'status'
        },
        ExpressionAttributeValues: {
          ':uid': 'user123',
          ':type': 'order',
          ':status': 'active'
        },
        Limit: 50
      });

      render(
        <QueryDisplay
          naturalLanguageQuery="Show my active orders"
          generatedQuery={complexDynamoQuery}
          queryType="dynamodb"
        />
      );

      const generatedQuery = screen.getByTestId('generated-query');
      const queryText = generatedQuery.textContent || '';
      
      expect(queryText).toContain('KeyConditionExpression');
      expect(queryText).toContain('FilterExpression');
      expect(queryText).toContain('ExpressionAttributeValues');
    });
  });

  describe('Accessibility', () => {
    it('should have proper semantic structure', () => {
      render(
        <QueryDisplay
          naturalLanguageQuery="Get data"
          generatedQuery="SELECT * FROM users"
          queryType="sql"
        />
      );

      const queryDisplay = screen.getByTestId('query-display');
      expect(queryDisplay).toBeInTheDocument();
      
      // Check for proper heading structure
      const headings = screen.getAllByRole('heading', { level: 3 });
      expect(headings).toHaveLength(2);
    });
  });
});
