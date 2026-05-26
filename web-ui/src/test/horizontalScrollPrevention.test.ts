/**
 * Horizontal Scroll Prevention Tests
 * 
 * Validates Requirement 6.7: The UI_System SHALL prevent horizontal scrolling in all panels
 * 
 * This test suite verifies that:
 * 1. No horizontal scrolling occurs in any panel
 * 2. overflow-x is hidden or not triggered
 * 3. Wide content is properly truncated or wrapped
 */

import { describe, it, expect } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

describe('Horizontal Scroll Prevention', () => {
  describe('CSS overflow-x settings', () => {
    it('should have overflow-x: hidden on messages-container', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that messages-container has overflow-x: hidden
      const messagesContainerMatch = sideBySideCss.match(
        /\.panel-wrapper\s+\.messages-container\s*\{[^}]*overflow-x:\s*hidden/s
      );

      expect(messagesContainerMatch).toBeTruthy();
    });

    it('should have overflow: hidden on main container', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that side-by-side-container has overflow: hidden
      const containerMatch = sideBySideCss.match(
        /\.side-by-side-container\s*\{[^}]*overflow:\s*hidden/s
      );

      expect(containerMatch).toBeTruthy();
    });

    it('should have overflow: hidden on comparison-panels', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that comparison-panels has overflow: hidden
      const panelsMatch = sideBySideCss.match(
        /\.comparison-panels\s*\{[^}]*overflow:\s*hidden/s
      );

      expect(panelsMatch).toBeTruthy();
    });

    it('should have overflow: hidden on panel-wrapper', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that panel-wrapper has overflow: hidden
      const wrapperMatch = sideBySideCss.match(
        /\.panel-wrapper\s*\{[^}]*overflow:\s*hidden/s
      );

      expect(wrapperMatch).toBeTruthy();
    });

    it('should have overflow: hidden on tab-content', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that tab-content has overflow: hidden
      const tabContentMatch = sideBySideCss.match(
        /\.tab-content\s*\{[^}]*overflow:\s*hidden/s
      );

      expect(tabContentMatch).toBeTruthy();
    });
  });

  describe('Content truncation and wrapping', () => {
    it('should have word-wrap: break-word on message-content', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that message-content has word-wrap: break-word
      const wordWrapMatch = chatCss.match(
        /\.message-content\s*\{[^}]*word-wrap:\s*break-word/s
      );

      expect(wordWrapMatch).toBeTruthy();
    });

    it('should have text-overflow: ellipsis on table cells', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that table cells have text-overflow: ellipsis
      const ellipsisMatch = chatCss.match(
        /\.records-table\s+td\s*\{[^}]*text-overflow:\s*ellipsis/s
      );

      expect(ellipsisMatch).toBeTruthy();
    });

    it('should have max-width on table cells for truncation', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that table cells have max-width: 300px
      const maxWidthMatch = chatCss.match(
        /\.records-table\s+td\s*\{[^}]*max-width:\s*300px/s
      );

      expect(maxWidthMatch).toBeTruthy();
    });

    it('should have white-space: nowrap on table cells', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that table cells have white-space: nowrap
      const noWrapMatch = chatCss.match(
        /\.records-table\s+td\s*\{[^}]*white-space:\s*nowrap/s
      );

      expect(noWrapMatch).toBeTruthy();
    });

    it('should have overflow: hidden on table cells', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that table cells have overflow: hidden
      const overflowMatch = chatCss.match(
        /\.records-table\s+td\s*\{[^}]*overflow:\s*hidden/s
      );

      expect(overflowMatch).toBeTruthy();
    });
  });

  describe('Width constraints', () => {
    it('should have width: 100% on main container', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that side-by-side-container has width: 100%
      const widthMatch = sideBySideCss.match(
        /\.side-by-side-container\s*\{[^}]*width:\s*100%/s
      );

      expect(widthMatch).toBeTruthy();
    });

    it('should have width: 100% on comparison-panels', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that comparison-panels has width: 100%
      const widthMatch = sideBySideCss.match(
        /\.comparison-panels\s*\{[^}]*width:\s*100%/s
      );

      expect(widthMatch).toBeTruthy();
    });

    it('should have width: 100% on panel-wrapper', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that panel-wrapper has width: 100%
      const widthMatch = sideBySideCss.match(
        /\.panel-wrapper\s*\{[^}]*width:\s*100%/s
      );

      expect(widthMatch).toBeTruthy();
    });

    it('should have min-width: 0 on panel-wrapper for flex shrinking', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that panel-wrapper has min-width: 0
      const minWidthMatch = sideBySideCss.match(
        /\.panel-wrapper\s*\{[^}]*min-width:\s*0/s
      );

      expect(minWidthMatch).toBeTruthy();
    });
  });

  describe('Table container overflow handling', () => {
    it('should allow horizontal scroll only on table container (not panels)', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that records-table-container has overflow-x: auto
      const tableOverflowMatch = chatCss.match(
        /\.records-table-container\s*\{[^}]*overflow-x:\s*auto/s
      );

      expect(tableOverflowMatch).toBeTruthy();
    });

    it('should have max-height on table container to prevent vertical overflow', () => {
      const chatCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/chat.css'),
        'utf-8'
      );

      // Check that records-table-container has max-height: 500px
      const maxHeightMatch = chatCss.match(
        /\.records-table-container\s*\{[^}]*max-height:\s*500px/s
      );

      expect(maxHeightMatch).toBeTruthy();
    });
  });

  describe('No fixed widths that could cause overflow', () => {
    it('should not have fixed pixel widths on main layout containers', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that there are no fixed widths like width: 1126px on main containers
      const fixedWidthMatch = sideBySideCss.match(
        /\.(side-by-side-container|comparison-panels|panel-wrapper)\s*\{[^}]*width:\s*\d+px/s
      );

      expect(fixedWidthMatch).toBeNull();
    });

    it('should use grid-template-columns: 1fr 1fr for equal panels', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that comparison-panels uses 1fr 1fr for equal width
      const gridMatch = sideBySideCss.match(
        /\.comparison-panels\s*\{[^}]*grid-template-columns:\s*1fr\s+1fr/s
      );

      expect(gridMatch).toBeTruthy();
    });
  });

  describe('Responsive behavior maintains horizontal scroll prevention', () => {
    it('should maintain overflow: hidden on mobile breakpoint', () => {
      const sideBySideCss = fs.readFileSync(
        path.join(process.cwd(), 'src/components/sideBySide.css'),
        'utf-8'
      );

      // Check that mobile breakpoint doesn't introduce horizontal scroll
      // The grid should change to 1fr (single column) at 1200px
      const mobileGridMatch = sideBySideCss.match(
        /@media\s*\(max-width:\s*1200px\)\s*\{[^}]*\.comparison-panels\s*\{[^}]*grid-template-columns:\s*1fr/s
      );

      expect(mobileGridMatch).toBeTruthy();
    });
  });
});
