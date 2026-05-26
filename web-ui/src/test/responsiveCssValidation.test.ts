/**
 * Responsive CSS Structure Validation
 * 
 * Tests Requirements 14.1, 14.2, 14.3, 14.4, 14.5
 * 
 * This test validates that the CSS file contains the correct responsive rules
 * without relying on JSDOM's limited media query support.
 */

import { describe, it, expect } from 'vitest';
import fs from 'fs';
import path from 'path';

describe('Responsive CSS Structure Validation', () => {
  let cssContent: string;

  beforeAll(() => {
    const cssPath = path.resolve(__dirname, '../components/sideBySide.css');
    cssContent = fs.readFileSync(cssPath, 'utf-8');
  });

  describe('Requirement 14.1: Side-by-Side Panels at ≥1200px', () => {
    it('should have grid layout with two equal columns as default', () => {
      // Check for the default grid layout
      expect(cssContent).toContain('grid-template-columns: 1fr 1fr');
    });

    it('should set comparison panels to full width', () => {
      expect(cssContent).toMatch(/\.comparison-panels\s*{[^}]*width:\s*100%/);
    });

    it('should use CSS Grid display', () => {
      expect(cssContent).toMatch(/\.comparison-panels\s*{[^}]*display:\s*grid/);
    });
  });

  describe('Requirement 14.2: Stacked Panels at <1200px', () => {
    it('should have media query at max-width 1200px', () => {
      expect(cssContent).toContain('@media (max-width: 1200px)');
    });

    it('should change to single column in media query', () => {
      // Extract media query content
      const mediaQueryMatch = cssContent.match(/@media \(max-width: 1200px\)\s*{([^}]+{[^}]+})+/s);
      expect(mediaQueryMatch).toBeTruthy();
      
      const mediaQueryContent = mediaQueryMatch![0];
      expect(mediaQueryContent).toContain('grid-template-columns: 1fr');
    });

    it('should remove right border and add bottom border in stacked layout', () => {
      const mediaQueryMatch = cssContent.match(/@media \(max-width: 1200px\)\s*{([^}]+{[^}]+})+/s);
      const mediaQueryContent = mediaQueryMatch![0];
      
      expect(mediaQueryContent).toContain('border-right: none');
      expect(mediaQueryContent).toContain('border-bottom: 1px solid var(--border)');
    });
  });

  describe('Requirement 14.3: Panel Label Description Visibility', () => {
    it('should hide label descriptions in mobile media query', () => {
      const mediaQueryMatch = cssContent.match(/@media \(max-width: 1200px\)\s*{([^}]+{[^}]+})+/s);
      const mediaQueryContent = mediaQueryMatch![0];
      
      expect(mediaQueryContent).toMatch(/\.label-description\s*{[^}]*display:\s*none/);
    });

    it('should have label description visible by default (no display:none outside media query)', () => {
      // Extract the default .label-description rule (before media query)
      const beforeMediaQuery = cssContent.split('@media (max-width: 1200px)')[0];
      const labelDescMatch = beforeMediaQuery.match(/\.label-description\s*{[^}]+}/);
      
      expect(labelDescMatch).toBeTruthy();
      // Should NOT have display: none in default rule
      expect(labelDescMatch![0]).not.toContain('display: none');
    });
  });

  describe('Requirement 14.4: Readable Font Sizes', () => {
    it('should have header h1 font size ≥20px', () => {
      const h1Match = cssContent.match(/\.side-by-side-header h1\s*{[^}]*font-size:\s*(\d+)px/);
      expect(h1Match).toBeTruthy();
      
      const fontSize = parseInt(h1Match![1]);
      expect(fontSize).toBeGreaterThanOrEqual(20);
    });

    it('should have tab button font size ≥14px', () => {
      const tabMatch = cssContent.match(/\.tab-button\s*{[^}]*font-size:\s*(\d+)px/);
      expect(tabMatch).toBeTruthy();
      
      const fontSize = parseInt(tabMatch![1]);
      expect(fontSize).toBeGreaterThanOrEqual(14);
    });

    it('should have panel label font size ≥14px', () => {
      const labelMatch = cssContent.match(/\.panel-label\s*{[^}]*font-size:\s*(\d+)px/);
      expect(labelMatch).toBeTruthy();
      
      const fontSize = parseInt(labelMatch![1]);
      expect(fontSize).toBeGreaterThanOrEqual(14);
    });

    it('should have connection badge font size ≥14px', () => {
      const badgeMatch = cssContent.match(/\.connection-badge\s*{[^}]*font-size:\s*(\d+)px/);
      expect(badgeMatch).toBeTruthy();
      
      const fontSize = parseInt(badgeMatch![1]);
      expect(fontSize).toBeGreaterThanOrEqual(14);
    });

    it('should have sign out button font size ≥14px', () => {
      const btnMatch = cssContent.match(/\.btn-signout\s*{[^}]*font-size:\s*(\d+)px/);
      expect(btnMatch).toBeTruthy();
      
      const fontSize = parseInt(btnMatch![1]);
      expect(fontSize).toBeGreaterThanOrEqual(14);
    });
  });

  describe('Requirement 14.5: Touch-Friendly Button Sizes', () => {
    it('should have tab button min-height of 44px', () => {
      const tabMatch = cssContent.match(/\.tab-button\s*{[^}]*min-height:\s*(\d+)px/);
      expect(tabMatch).toBeTruthy();
      
      const minHeight = parseInt(tabMatch![1]);
      expect(minHeight).toBeGreaterThanOrEqual(44);
    });

    it('should have sign out button min-height of 44px', () => {
      const btnMatch = cssContent.match(/\.btn-signout\s*{[^}]*min-height:\s*(\d+)px/);
      expect(btnMatch).toBeTruthy();
      
      const minHeight = parseInt(btnMatch![1]);
      expect(minHeight).toBeGreaterThanOrEqual(44);
    });

    it('should have increased padding for tab buttons on mobile', () => {
      const mobileMediaQuery = cssContent.match(/@media \(max-width: 768px\)\s*{([^}]+{[^}]+})+/s);
      expect(mobileMediaQuery).toBeTruthy();
      
      const mobileContent = mobileMediaQuery![0];
      expect(mobileContent).toMatch(/\.tab-button\s*{[^}]*padding:\s*\d+px\s+\d+px/);
    });

    it('should have increased padding for sign out button on mobile', () => {
      const mobileMediaQuery = cssContent.match(/@media \(max-width: 768px\)\s*{([^}]+{[^}]+})+/s);
      const mobileContent = mobileMediaQuery![0];
      
      expect(mobileContent).toMatch(/\.btn-signout\s*{[^}]*padding:\s*\d+px\s+\d+px/);
    });

    it('should have mobile-specific min-height of 48px for better touch targets', () => {
      const mobileMediaQuery = cssContent.match(/@media \(max-width: 768px\)\s*{([^}]+{[^}]+})+/s);
      const mobileContent = mobileMediaQuery![0];
      
      // Should have 48px min-height on mobile for even better touch targets
      expect(mobileContent).toContain('min-height: 48px');
    });
  });

  describe('Full-Width Components', () => {
    it('should have header with 100% width', () => {
      expect(cssContent).toMatch(/\.side-by-side-header\s*{[^}]*width:\s*100%/);
    });

    it('should have tab navigation with 100% width', () => {
      expect(cssContent).toMatch(/\.tab-navigation\s*{[^}]*width:\s*100%/);
    });
  });

  describe('Responsive Breakpoint Consistency', () => {
    it('should use consistent 1200px breakpoint for layout changes', () => {
      const breakpoints = cssContent.match(/@media \(max-width: (\d+)px\)/g);
      expect(breakpoints).toBeTruthy();
      
      // Should have at least one 1200px breakpoint
      const has1200 = breakpoints!.some(bp => bp.includes('1200'));
      expect(has1200).toBe(true);
    });

    it('should have mobile-specific breakpoint at 768px', () => {
      expect(cssContent).toContain('@media (max-width: 768px)');
    });

    it('should not have conflicting breakpoints between 768px and 1200px', () => {
      const breakpoints = cssContent.match(/@media \(max-width: (\d+)px\)/g);
      
      if (breakpoints) {
        const widths = breakpoints.map(bp => {
          const match = bp.match(/(\d+)px/);
          return match ? parseInt(match[1]) : 0;
        });
        
        // Should only have 768px and 1200px (or similar standard breakpoints)
        const uniqueWidths = [...new Set(widths)];
        expect(uniqueWidths.length).toBeLessThanOrEqual(3); // Allow for 2-3 breakpoints max
      }
    });
  });

  describe('CSS Grid Implementation', () => {
    it('should use CSS Grid for comparison panels', () => {
      expect(cssContent).toMatch(/\.comparison-panels\s*{[^}]*display:\s*grid/);
    });

    it('should have gap set to 0 (using borders instead)', () => {
      expect(cssContent).toMatch(/\.comparison-panels\s*{[^}]*gap:\s*0/);
    });

    it('should have overflow hidden to prevent scroll issues', () => {
      expect(cssContent).toMatch(/\.comparison-panels\s*{[^}]*overflow:\s*hidden/);
    });

    it('should have min-height: 0 for proper flex shrinking', () => {
      expect(cssContent).toMatch(/\.comparison-panels\s*{[^}]*min-height:\s*0/);
    });
  });
});
