"""
Quick fix script to add proper spacing to all entity responses
"""

import re

# Read the file
with open('simple_chatbot.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace all content arrays with double newlines
# Pattern: "content": [ ... list of strings ... ]

def add_spacing(match):
    """Add double newlines between list items"""
    full_match = match.group(0)
    # Replace ",\n" with ",\n\n" within content arrays
    spaced = full_match.replace('",\n                    "', '",\n\n                    "')
    return spaced

# Apply to all "content": [...] blocks
pattern = r'"content":\s*\[(.*?)\]'
content = re.sub(pattern, add_spacing, content, flags=re.DOTALL)

# Write back
with open('simple_chatbot.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed all entity response formatting!")
print("All responses now have proper line spacing")
