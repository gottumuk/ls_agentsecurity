#!/bin/bash

# Styling Verification Script
# Verifies that all styling requirements are met

echo "=================================="
echo "Livestream Styling Verification"
echo "=================================="
echo ""

# Check if Tailwind is installed
echo "1. Checking Tailwind CSS installation..."
if npm list tailwindcss > /dev/null 2>&1; then
  echo "   ✓ Tailwind CSS is installed"
  npm list tailwindcss | grep tailwindcss
else
  echo "   ✗ Tailwind CSS is NOT installed"
  exit 1
fi
echo ""

# Check if PostCSS plugin is installed
echo "2. Checking PostCSS plugin..."
if npm list @tailwindcss/postcss > /dev/null 2>&1; then
  echo "   ✓ @tailwindcss/postcss is installed"
else
  echo "   ✗ @tailwindcss/postcss is NOT installed"
  exit 1
fi
echo ""

# Check if configuration files exist
echo "3. Checking configuration files..."
if [ -f "tailwind.config.js" ]; then
  echo "   ✓ tailwind.config.js exists"
else
  echo "   ✗ tailwind.config.js is missing"
  exit 1
fi

if [ -f "postcss.config.js" ]; then
  echo "   ✓ postcss.config.js exists"
else
  echo "   ✗ postcss.config.js is missing"
  exit 1
fi
echo ""

# Check if style files exist
echo "4. Checking style files..."
STYLE_FILES=(
  "src/index.css"
  "src/styles/livestream.css"
  "src/components/chat.css"
  "src/components/securityEvent.css"
  "src/components/queryDisplay.css"
)

for file in "${STYLE_FILES[@]}"; do
  if [ -f "$file" ]; then
    echo "   ✓ $file exists"
  else
    echo "   ✗ $file is missing"
    exit 1
  fi
done
echo ""

# Check if Tailwind import is in index.css
echo "5. Checking Tailwind import..."
if grep -q "@import \"tailwindcss\"" src/index.css; then
  echo "   ✓ Tailwind CSS imported in index.css"
else
  echo "   ✗ Tailwind CSS import missing in index.css"
  exit 1
fi
echo ""

# Check if livestream.css is imported
echo "6. Checking livestream.css import..."
if grep -q "livestream.css" src/main.tsx; then
  echo "   ✓ livestream.css imported in main.tsx"
else
  echo "   ✗ livestream.css import missing in main.tsx"
  exit 1
fi
echo ""

# Verify CSS custom properties are defined
echo "7. Checking CSS custom properties..."
if grep -q "security-unauthorized:" src/index.css && \
   grep -q "security-blocked:" src/index.css && \
   grep -q "security-filtered:" src/index.css; then
  echo "   ✓ Security color variables defined"
else
  echo "   ✗ Security color variables missing"
  exit 1
fi
echo ""

# Try to build the project
echo "8. Building project..."
if npm run build > /dev/null 2>&1; then
  echo "   ✓ Build succeeded"
  
  # Check bundle size
  if [ -d "dist/assets" ]; then
    CSS_SIZE=$(du -sh dist/assets/*.css 2>/dev/null | awk '{print $1}' | head -1)
    echo "   ✓ CSS bundle size: $CSS_SIZE"
  fi
else
  echo "   ✗ Build failed"
  exit 1
fi
echo ""

# Check documentation
echo "9. Checking documentation..."
DOC_FILES=(
  "LIVESTREAM_STYLING_GUIDE.md"
  "STYLING_TEST_INSTRUCTIONS.md"
  "TASK_7.22_IMPLEMENTATION.md"
)

for file in "${DOC_FILES[@]}"; do
  if [ -f "$file" ]; then
    echo "   ✓ $file exists"
  else
    echo "   ✗ $file is missing"
  fi
done
echo ""

echo "=================================="
echo "✓ All styling requirements verified!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Run 'npm run dev' to start development server"
echo "2. Open http://localhost:5173 in browser"
echo "3. Test on 1080p display (1920x1080)"
echo "4. Test on 4K display (3840x2160)"
echo "5. Verify readability from 6 feet away"
echo "6. Test in both light and dark modes"
echo "7. Review STYLING_TEST_INSTRUCTIONS.md for detailed checklist"
echo ""
