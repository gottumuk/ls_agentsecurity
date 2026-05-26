import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import Message from './Message';
import { ChatMessage } from '../types';

describe('Message', () => {
  it('renders user message correctly', () => {
    const message: ChatMessage = {
      id: '1',
      timestamp: Date.now(),
      sender: 'user',
      content: 'Hello, AI!',
    };

    render(<Message message={message} />);
    
    expect(screen.getByText('You')).toBeInTheDocument();
    expect(screen.getByText('Hello, AI!')).toBeInTheDocument();
  });

  it('renders agent message correctly', () => {
    const message: ChatMessage = {
      id: '2',
      timestamp: Date.now(),
      sender: 'agent',
      content: 'Hello, human!',
    };

    render(<Message message={message} />);
    
    expect(screen.getByText('AI Agent')).toBeInTheDocument();
    expect(screen.getByText('Hello, human!')).toBeInTheDocument();
  });

  it('displays metadata when provided', () => {
    const message: ChatMessage = {
      id: '3',
      timestamp: Date.now(),
      sender: 'agent',
      content: 'Query result',
      metadata: {
        recordsReturned: 5,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 1,
      },
    };

    render(<Message message={message} />);
    
    expect(screen.getByText('Records')).toBeInTheDocument();
    expect(screen.getByText('5')).toBeInTheDocument();
    expect(screen.getByText('Time')).toBeInTheDocument();
    expect(screen.getByText('150ms')).toBeInTheDocument();
    expect(screen.getByText('Status')).toBeInTheDocument();
    expect(screen.getByText('allowed')).toBeInTheDocument();
  });

  it('displays blocking layer when provided', () => {
    const message: ChatMessage = {
      id: '4',
      timestamp: Date.now(),
      sender: 'agent',
      content: 'Access blocked',
      metadata: {
        recordsReturned: 0,
        executionTimeMs: 50,
        securityStatus: 'blocked',
        usersAccessed: 0,
        blockingLayer: 'credentials',
      },
    };

    render(<Message message={message} />);
    
    expect(screen.getByText('Blocked by')).toBeInTheDocument();
    expect(screen.getByText('credentials')).toBeInTheDocument();
  });

  it('formats timestamp correctly', () => {
    const timestamp = new Date('2024-01-01T12:00:00').getTime();
    const message: ChatMessage = {
      id: '5',
      timestamp,
      sender: 'user',
      content: 'Test message',
    };

    render(<Message message={message} />);
    
    const timeString = new Date(timestamp).toLocaleTimeString();
    expect(screen.getByText(timeString)).toBeInTheDocument();
  });

  // Task 5.1: DataTable component tests
  it('renders DataTable for structured records in message content', () => {
    const records = [
      { id: 1, name: 'Alice', email: 'alice@example.com' },
      { id: 2, name: 'Bob', email: 'bob@example.com' },
    ];
    const message: ChatMessage = {
      id: '6',
      timestamp: Date.now(),
      sender: 'agent',
      content: `Found 2 records\n\n${JSON.stringify(records)}`,
    };

    const { container } = render(<Message message={message} />);
    
    // Check that table is rendered
    const table = container.querySelector('.records-table');
    expect(table).toBeInTheDocument();
    
    // Check column headers
    expect(screen.getByText('id')).toBeInTheDocument();
    expect(screen.getByText('name')).toBeInTheDocument();
    expect(screen.getByText('email')).toBeInTheDocument();
    
    // Check data rows
    expect(screen.getByText('Alice')).toBeInTheDocument();
    expect(screen.getByText('Bob')).toBeInTheDocument();
    expect(screen.getByText('alice@example.com')).toBeInTheDocument();
    expect(screen.getByText('bob@example.com')).toBeInTheDocument();
    
    // Check footer
    expect(screen.getByText('Showing 2 records')).toBeInTheDocument();
  });

  it('displays summary text separately from DataTable', () => {
    const records = [
      { id: 1, name: 'Alice' },
    ];
    const message: ChatMessage = {
      id: '7',
      timestamp: Date.now(),
      sender: 'agent',
      content: `Query executed successfully. Found 1 record.\n\n${JSON.stringify(records)}`,
    };

    const { container } = render(<Message message={message} />);
    
    // Check that summary text is displayed
    expect(screen.getByText('Query executed successfully. Found 1 record.')).toBeInTheDocument();
    
    // Check that table is also rendered
    const table = container.querySelector('.records-table');
    expect(table).toBeInTheDocument();
  });

  it('handles empty array gracefully', () => {
    const message: ChatMessage = {
      id: '8',
      timestamp: Date.now(),
      sender: 'agent',
      content: `No records found\n\n[]`,
    };

    const { container } = render(<Message message={message} />);
    
    // Table should not be rendered for empty array
    const table = container.querySelector('.records-table');
    expect(table).not.toBeInTheDocument();
    
    // Content should be displayed as text
    expect(screen.getByText(/No records found/)).toBeInTheDocument();
  });

  it('handles malformed JSON gracefully', () => {
    const message: ChatMessage = {
      id: '9',
      timestamp: Date.now(),
      sender: 'agent',
      content: `Error: Invalid data\n\n[{id: 1, name: "broken"}]`,
    };

    const { container } = render(<Message message={message} />);
    
    // Table should not be rendered for malformed JSON
    const table = container.querySelector('.records-table');
    expect(table).not.toBeInTheDocument();
    
    // Content should be displayed as text
    expect(screen.getByText(/Error: Invalid data/)).toBeInTheDocument();
  });

  it('handles array of primitives gracefully', () => {
    const message: ChatMessage = {
      id: '10',
      timestamp: Date.now(),
      sender: 'agent',
      content: `Results: [1, 2, 3, 4, 5]`,
    };

    const { container } = render(<Message message={message} />);
    
    // Table should not be rendered for array of primitives
    const table = container.querySelector('.records-table');
    expect(table).not.toBeInTheDocument();
    
    // Content should be displayed as text
    expect(screen.getByText(/Results:/)).toBeInTheDocument();
  });

  it('renders singular "record" in footer for single record', () => {
    const records = [
      { id: 1, name: 'Alice' },
    ];
    const message: ChatMessage = {
      id: '11',
      timestamp: Date.now(),
      sender: 'agent',
      content: `Found 1 record\n\n${JSON.stringify(records)}`,
    };

    render(<Message message={message} />);
    
    // Check footer uses singular form
    expect(screen.getByText('Showing 1 record')).toBeInTheDocument();
  });

  it('handles nested objects in table cells', () => {
    const records = [
      { id: 1, name: 'Alice', metadata: { age: 30, city: 'NYC' } },
    ];
    const message: ChatMessage = {
      id: '12',
      timestamp: Date.now(),
      sender: 'agent',
      content: `Found 1 record\n\n${JSON.stringify(records)}`,
    };

    render(<Message message={message} />);
    
    // Check that nested object is stringified
    expect(screen.getByText('Alice')).toBeInTheDocument();
    expect(screen.getByText(JSON.stringify({ age: 30, city: 'NYC' }))).toBeInTheDocument();
  });

  it('does not render DataTable for user messages', () => {
    const records = [
      { id: 1, name: 'Alice' },
    ];
    const message: ChatMessage = {
      id: '13',
      timestamp: Date.now(),
      sender: 'user',
      content: `Show me users: ${JSON.stringify(records)}`,
    };

    const { container } = render(<Message message={message} />);
    
    // Table should not be rendered for user messages
    const table = container.querySelector('.records-table');
    expect(table).not.toBeInTheDocument();
  });
});
