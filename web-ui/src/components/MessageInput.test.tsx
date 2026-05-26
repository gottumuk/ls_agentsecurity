import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import MessageInput from './MessageInput';

describe('MessageInput', () => {
  it('renders input field and send button', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    expect(screen.getByTestId('message-input')).toBeInTheDocument();
    expect(screen.getByTestId('send-button')).toBeInTheDocument();
  });

  it('calls onSendMessage when form is submitted', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    const input = screen.getByTestId('message-input');
    const button = screen.getByTestId('send-button');
    
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.click(button);
    
    expect(onSendMessage).toHaveBeenCalledWith('Test message');
  });

  it('clears input after sending message', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    const input = screen.getByTestId('message-input') as HTMLTextAreaElement;
    const button = screen.getByTestId('send-button');
    
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.click(button);
    
    expect(input.value).toBe('');
  });

  it('does not send empty messages', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    const button = screen.getByTestId('send-button');
    fireEvent.click(button);
    
    expect(onSendMessage).not.toHaveBeenCalled();
  });

  it('trims whitespace from messages', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    const input = screen.getByTestId('message-input');
    const button = screen.getByTestId('send-button');
    
    fireEvent.change(input, { target: { value: '  Test message  ' } });
    fireEvent.click(button);
    
    expect(onSendMessage).toHaveBeenCalledWith('Test message');
  });

  it('submits on Enter key (without Shift)', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    const input = screen.getByTestId('message-input');
    
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: false });
    
    expect(onSendMessage).toHaveBeenCalledWith('Test message');
  });

  it('does not submit on Shift+Enter', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} />);
    
    const input = screen.getByTestId('message-input');
    
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: true });
    
    expect(onSendMessage).not.toHaveBeenCalled();
  });

  it('disables input when disabled prop is true', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} disabled={true} />);
    
    const input = screen.getByTestId('message-input');
    const button = screen.getByTestId('send-button');
    
    expect(input).toBeDisabled();
    expect(button).toBeDisabled();
  });

  it('displays custom placeholder', () => {
    const onSendMessage = vi.fn();
    render(<MessageInput onSendMessage={onSendMessage} placeholder="Custom placeholder" />);
    
    const input = screen.getByTestId('message-input');
    expect(input).toHaveAttribute('placeholder', 'Custom placeholder');
  });
});
