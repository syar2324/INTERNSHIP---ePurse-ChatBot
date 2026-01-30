"""
Script to remove all ePurse links and contact info from bot
"""

import re

# Read file
with open('simple_chatbot.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove lines containing ePurse links
patterns_to_remove = [
    r'.*Visit:.*epurse\.sa.*\n',
    r'.*Complete Guide:.*support_portal.*\n',
    r'.*Need Help\?.*support_portal.*\n',
    r'.*Email:.*support@epurse\.sa.*\n',
    r'.*WhatsApp:.*\+966.*\n',
    r'.*Live Chat:.*agent_chat.*\n',
    r'.*Twitter:.*@ePurseSA.*\n',
    r'.*Contact support:.*920-xxx-xxx.*\n',
    r'.*Direct Chat Link:.*agent_chat.*\n',
    r'.*Download Apps:.*\n',
    r'.*Android:.*download_android.*\n',
    r'.*iOS:.*download_ios.*\n',
    r'.*Full Policy:.*privacy.*\n',
    r'.*Terms:.*terms.*\n',
    r'.*SAMA Compliant:.*sama_regulations.*\n',
    r'.*INSURANCE SERVICES.*\n.*insurance_providers.*\n',
    r'.*LOAN SERVICES.*\n.*loan_services.*\n',
]

for pattern in patterns_to_remove:
    content = re.sub(pattern, '', content)

# Write back
with open('simple_chatbot.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Removed all ePurse links and contact info!")
