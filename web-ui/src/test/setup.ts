import '@testing-library/jest-dom';
import { vi } from 'vitest';

// Mock CSS imports
const mockCSSModule = new Proxy({}, {
  get: () => '',
});

// @ts-ignore
global.CSS = mockCSSModule;

// Mock scrollIntoView for jsdom
Element.prototype.scrollIntoView = vi.fn();
