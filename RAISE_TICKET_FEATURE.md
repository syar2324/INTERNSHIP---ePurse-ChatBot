# Raise Ticket Feature Documentation

## Overview
Users can now manually raise tickets/complaints through multiple methods, similar to how the existing complaint detection system works.

## Features Added

### 1. Manual Ticket Creation
Users can explicitly request to raise a ticket using various phrases:
- "raise ticket"
- "create ticket"
- "new ticket"
- "open ticket"
- "file complaint"
- "lodge complaint"
- "raise complaint"
- "new complaint"

### 2. GUI Integration
- **Raise Ticket Button**: Added a prominent button in the GUI for easy access
- **Quick Action**: "Raise Ticket" added to quick action buttons
- **Visual Feedback**: Clear visual indicators when ticket creation starts

### 3. Ticket Creation Flow

#### Step 1: Initiation
User clicks "Raise Ticket" button or types "raise ticket"

**Bot Response:**
```
🎫 NEW TICKET

I'll help you raise a ticket. Please describe your issue:

For example:
• Transaction failed
• Money deducted but service not received
• Unable to access account
• Payment not reflected
• Any other issue

Please provide details about your issue:
```

#### Step 2: Issue Description
User describes their problem

**Bot Response:**
- Detects transaction (if applicable)
- Creates ticket immediately
- Shows ticket ID and priority
- Asks for confirmation

#### Step 3: Confirmation & Resolution
Follows the existing complaint flow:
1. Transaction confirmation
2. System status check
3. Agreement/disagreement handling
4. Escalation (if needed)
5. Contact preference selection
6. Time preference selection
7. Final confirmation

## Usage Examples

### Example 1: Via Chat
```
User: I want to raise a ticket
Bot: 🎫 NEW TICKET
     I'll help you raise a ticket. Please describe your issue...

User: My payment failed but money was deducted
Bot: 🎯 COMPLAINT DETECTED
     I understand you're experiencing an issue...
     🎫 Ticket created: #a1b2c3d4
```

### Example 2: Via GUI Button
1. Click "Raise Ticket" button
2. Bot prompts for issue description
3. Type your issue
4. Follow the guided flow

### Example 3: Via Quick Action
1. Click "Raise Ticket" in quick actions
2. Bot starts ticket creation flow
3. Describe your issue
4. Complete the flow

## Technical Implementation

### Files Modified

#### 1. complaint_system_enhanced.py
Added `start_new_ticket()` method:
```python
def start_new_ticket(self, user_id: str) -> str:
    """Start new ticket creation flow"""
    # Resets session and initializes new ticket flow
    # Returns prompt for user to describe issue
```

#### 2. conversational_bot.py
Added ticket keyword detection in `chat()` method:
```python
# Check for new ticket request
ticket_keywords = ['raise ticket', 'create ticket', ...]
if any(kw in user_message.lower() for kw in ticket_keywords):
    return self.base_bot.complaint_system.start_new_ticket(...)
```

#### 3. test_gui.py
- Added "Raise Ticket" button
- Added `raise_ticket()` method
- Updated quick actions

## Ticket Lifecycle

```
User Request → Ticket Creation → Issue Description → 
Transaction Detection → System Analysis → 
User Confirmation → Resolution/Escalation → 
Contact Preference → Time Preference → Final Confirmation
```

## Ticket Storage

All tickets are stored in `tickets_storage.json` with:
- Unique ticket ID
- User ID
- Status (open, in_progress, escalated, resolved, closed)
- Priority (low, medium, high, urgent)
- Initial message
- Timestamps
- Notes/updates
- Contact preferences
- Resolution details

## Ticket Statuses

1. **OPEN**: Newly created ticket
2. **IN_PROGRESS**: Being handled by system/agent
3. **WAITING_USER**: Awaiting user response
4. **WAITING_AGENT**: Awaiting agent response
5. **ESCALATED**: Escalated to specialist team
6. **RESOLVED**: Issue resolved
7. **CLOSED**: Ticket closed

## Priority Levels

- **URGENT**: Fraud, unauthorized access, hacked account
- **HIGH**: Missing money, wrong amount, double charge
- **MEDIUM**: General issues
- **LOW**: Minor queries

## Testing

Run the test script:
```bash
python test_raise_ticket.py
```

This will simulate a complete ticket creation flow.

## Benefits

1. **User Control**: Users can proactively raise tickets
2. **Clear Process**: Guided step-by-step flow
3. **Multiple Entry Points**: Button, chat, quick actions
4. **Consistent Experience**: Same flow as automatic complaint detection
5. **Full Tracking**: All tickets stored and trackable

## Future Enhancements

1. Ticket status tracking page
2. Email notifications
3. SMS alerts
4. Ticket history view
5. Ticket search functionality
6. Bulk ticket operations
7. Agent assignment system
8. SLA tracking
9. Customer satisfaction surveys
10. Analytics dashboard
