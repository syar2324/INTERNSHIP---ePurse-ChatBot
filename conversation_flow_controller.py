"""
Conversation Flow Controller - Paytm Style
Controls every step of customer support journey
"""

from enum import Enum
from typing import Dict, Optional, Tuple

class FlowState(Enum):
    INITIAL = "initial"
    SEND_MONEY = "send_money"
    RECEIVE_MONEY = "receive_money"
    VOUCHER = "voucher"
    CASH_IN = "cash_in"
    CASH_OUT = "cash_out"
    PAY_BILLS = "pay_bills"
    BANKING_SERVICES = "banking_services"
    PROFILE = "profile"
    SECURITY = "security"
    REGISTRATION = "registration"
    SUPPORT = "support"

class ConversationFlowController:
    def __init__(self, kb):
        self.kb = kb
        self.user_sessions = {}
    
    def process(self, user_id: str, message: str) -> str:
        """Control conversation flow step by step"""
        
        # Initialize session
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'state': FlowState.INITIAL,
                'data': {},
                'step': 0
            }
        
        session = self.user_sessions[user_id]
        
        # Route based on state
        if session['state'] == FlowState.INITIAL:
            return self._handle_initial(user_id, message)
        elif session['state'] == FlowState.SEND_MONEY:
            return self._handle_send_money_flow(user_id, message)
        elif session['state'] == FlowState.VOUCHER:
            return self._handle_voucher_flow(user_id, message)
        elif session['state'] == FlowState.PAY_BILLS:
            return self._handle_pay_bills_flow(user_id, message)
        elif session['state'] == FlowState.BANKING_SERVICES:
            return self._handle_banking_services_flow(user_id, message)
        elif session['state'] == FlowState.PROFILE:
            return self._handle_profile_flow(user_id, message)
        elif session['state'] == FlowState.SECURITY:
            return self._handle_security_flow(user_id, message)
        elif session['state'] == FlowState.REGISTRATION:
            return self._handle_registration_flow(user_id, message)
        elif session['state'] == FlowState.SUPPORT:
            return self._handle_support_flow(user_id, message)
        
        return self._show_menu()
    
    def _handle_initial(self, user_id: str, message: str) -> str:
        """Detect intent and start appropriate flow"""
        msg = message.lower()
        
        # Handle greetings first
        if any(word in msg for word in ['hi', 'hello', 'hey', 'assalam']):
            return "😊 Hi there! It's nice to meet you. Is there something I can help you with or would you like to chat? 😊"
        
        # Handle ePurse information requests
        if any(word in msg for word in ['epurse', 'e-purse', 'about epurse', 'tell about epurse', 'what is epurse']):
            return "😊 ePurse is a popular digital payment platform that offers a wide range of services, including mobile recharge, bill payments, and money transfers. It's a convenient way to make payments and manage your finances on the go! 📱\n\nWhat would you like to know about ePurse specifically? Are you looking for help with a particular service or feature? 😊"
        
        if 'send' in msg or 'transfer' in msg:
            self.user_sessions[user_id]['state'] = FlowState.SEND_MONEY
            return self._start_send_money_flow(user_id)
        
        if 'voucher' in msg:
            self.user_sessions[user_id]['state'] = FlowState.VOUCHER
            return self._start_voucher_flow(user_id)
        
        if 'bill' in msg or 'pay bill' in msg or 'electricity' in msg or 'water' in msg:
            self.user_sessions[user_id]['state'] = FlowState.PAY_BILLS
            return self._start_pay_bills_flow(user_id)
        
        if 'banking' in msg or 'bank' in msg or 'banking services' in msg:
            self.user_sessions[user_id]['state'] = FlowState.BANKING_SERVICES
            return self._start_banking_services_flow(user_id)
        
        if 'profile' in msg or 'nominee' in msg or 'qr code' in msg:
            self.user_sessions[user_id]['state'] = FlowState.PROFILE
            return self._start_profile_flow(user_id)
        
        if 'security' in msg or 'pin' in msg or 'mfa' in msg:
            self.user_sessions[user_id]['state'] = FlowState.SECURITY
            return self._start_security_flow(user_id)
        
        if 'register' in msg or 'registration' in msg or 'sign up' in msg:
            self.user_sessions[user_id]['state'] = FlowState.REGISTRATION
            return self._start_registration_flow(user_id)
        
        if 'support' in msg or 'help' in msg or 'contact' in msg:
            self.user_sessions[user_id]['state'] = FlowState.SUPPORT
            return self._start_support_flow(user_id)
        
        return self._show_menu()
    
    def _start_send_money_flow(self, user_id: str) -> str:
        """Start controlled send money flow"""
        self.user_sessions[user_id]['step'] = 1
        return """SEND MONEY

Step 1 of 4: Enter recipient's mobile number
Format: 05XXXXXXXX

Reply with the mobile number."""
    
    def _handle_send_money_flow(self, user_id: str, message: str) -> str:
        """Guide through send money steps"""
        session = self.user_sessions[user_id]
        step = session['step']
        
        if step == 1:
            # Validate mobile
            if not message.startswith('05') or len(message) != 10:
                return "❌ Invalid format. Please enter 10-digit number starting with 05"
            
            session['data']['mobile'] = message
            session['step'] = 2
            return f"""✅ Mobile: {message}

Step 2 of 4: Enter amount in SAR
Min: 1 SAR | Max: 10,000 SAR

Reply with amount."""
        
        elif step == 2:
            # Validate amount
            try:
                amount = float(message)
                if amount < 1 or amount > 10000:
                    return "❌ Amount must be between 1 and 10,000 SAR"
            except:
                return "❌ Please enter valid number"
            
            session['data']['amount'] = amount
            session['step'] = 3
            return f"""✅ Amount: {amount} SAR

Step 3 of 4: Add message (optional)
Max 100 characters

Reply with message or type 'skip'"""
        
        elif step == 3:
            if message.lower() != 'skip':
                session['data']['message'] = message
            
            session['step'] = 4
            mobile = session['data']['mobile']
            amount = session['data']['amount']
            msg = session['data'].get('message', 'No message')
            
            return f"""REVIEW TRANSACTION

To: {mobile}
Amount: {amount} SAR
Message: {msg}

Reply 'confirm' to send or 'cancel' to abort"""
        
        elif step == 4:
            if message.lower() == 'confirm':
                # Reset session
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ TRANSACTION SUCCESSFUL

{session['data']['amount']} SAR sent to {session['data']['mobile']}

Transaction ID: TXN{user_id[:6]}
Time: Now

Need anything else?"""
            else:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return "❌ Transaction cancelled.\n\nHow can I help you?"
        
        return self._show_menu()
    
    def _start_voucher_flow(self, user_id: str) -> str:
        """Start voucher purchase flow"""
        self.user_sessions[user_id]['step'] = 1
        return """VOUCHER PURCHASE

Step 1 of 9: Enter recipient's phone number
Format: 05XXXXXXXX

Reply with phone number."""
    
    def _handle_voucher_flow(self, user_id: str, message: str) -> str:
        """Guide through voucher steps"""
        session = self.user_sessions[user_id]
        step = session['step']
        
        if step == 1:
            if not message.startswith('05'):
                return "❌ Invalid. Enter 10-digit number starting with 05"
            session['data']['phone'] = message
            session['step'] = 2
            return f"""✅ Phone: {message}

Step 2 of 9: Enter recipient's name

Reply with full name."""
        
        elif step == 2:
            session['data']['name'] = message
            session['step'] = 3
            return f"""✅ Name: {message}

Step 3 of 9: Select ID Type

1. National ID
2. Iqama
3. Passport
4. Other

Reply with number (1-4)"""
        
        elif step == 3:
            id_types = {1: "National ID", 2: "Iqama", 3: "Passport", 4: "Other"}
            try:
                choice = int(message)
                if choice not in id_types:
                    return "❌ Invalid. Reply 1, 2, 3, or 4"
                session['data']['id_type'] = id_types[choice]
                session['step'] = 4
                return f"""✅ ID Type: {id_types[choice]}

Step 4 of 9: Enter ID Number

Reply with ID number."""
            except:
                return "❌ Invalid. Reply 1, 2, 3, or 4"
        
        elif step == 4:
            session['data']['id_number'] = message
            session['step'] = 5
            return f"""✅ ID: {message}

Step 5 of 9: Select Province

1. Riyadh
2. Makkah
3. Eastern Province
4. Madinah

Reply with number (1-4)"""
        
        elif step == 5:
            provinces = {1: "Riyadh", 2: "Makkah", 3: "Eastern Province", 4: "Madinah"}
            try:
                choice = int(message)
                if choice not in provinces:
                    return "❌ Invalid. Reply 1, 2, 3, or 4"
                session['data']['province'] = provinces[choice]
                session['step'] = 6
                return f"""✅ Province: {provinces[choice]}

Step 6 of 9: Select District

1. District A
2. District B
3. District C

Reply with number (1-3)"""
            except:
                return "❌ Invalid. Reply 1, 2, 3, or 4"
        
        elif step == 6:
            districts = {1: "District A", 2: "District B", 3: "District C"}
            try:
                choice = int(message)
                session['data']['district'] = districts.get(choice, "District A")
                session['step'] = 7
                return """✅ District selected

Step 7 of 9: Select Village

1. Village 1
2. Village 2

Reply with number (1-2)"""
            except:
                session['data']['district'] = "District A"
                session['step'] = 7
                return """✅ District selected

Step 7 of 9: Select Village

1. Village 1
2. Village 2

Reply with number (1-2)"""
        
        elif step == 7:
            session['data']['village'] = f"Village {message}"
            session['step'] = 8
            return """✅ Village selected

Step 8 of 9: Enter full address

Reply with complete address."""
        
        elif step == 8:
            session['data']['address'] = message
            session['step'] = 9
            return f"""✅ Address: {message}

Step 9 of 9: Enter voucher amount
Min: 50 SAR | Max: 5,000 SAR

Reply with amount."""
        
        elif step == 9:
            try:
                amount = float(message)
                if amount < 50 or amount > 5000:
                    return "❌ Amount must be between 50 and 5,000 SAR"
                
                session['data']['amount'] = amount
                
                # Show summary
                d = session['data']
                summary = f"""REVIEW VOUCHER PURCHASE

Phone: {d['phone']}
Name: {d['name']}
ID Type: {d['id_type']}
ID Number: {d['id_number']}
Province: {d['province']}
District: {d['district']}
Village: {d['village']}
Address: {d['address']}
Amount: {amount} SAR

Reply 'confirm' to purchase or 'cancel'"""
                session['step'] = 10
                return summary
            except:
                return "❌ Please enter valid amount"
        
        elif step == 10:
            if message.lower() == 'confirm':
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ VOUCHER PURCHASED

Amount: {session['data']['amount']} SAR
Voucher code sent to {session['data']['phone']} via SMS

Code: VOUCH{user_id[:4]}

Need anything else?"""
            else:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return "❌ Purchase cancelled.\n\nHow can I help you?"
        
        return self._show_menu()
    
    def _show_menu(self) -> str:
        return """How can I help you?

1. Send Money
2. Receive Money
3. Buy Voucher
4. Add Money
5. Withdraw Money
6. Pay Bills
7. Banking Services
8. Profile Management
9. Security Settings
10. Registration Help
11. Contact Support

Reply with option number or describe what you need."""
    
    def _start_pay_bills_flow(self, user_id: str) -> str:
        """Start bill payment flow"""
        self.user_sessions[user_id]['step'] = 1
        return """PAY BILLS

Select bill category:

1. Electricity (SEC)
2. Water (NWC)
3. Gas
4. TV Cable
5. Credit Card
6. Internet
7. Phone
8. Insurance
9. Rent
10. Tax
11. School Fees
12. Hospital

Reply with number (1-12)"""
    
    def _handle_pay_bills_flow(self, user_id: str, message: str) -> str:
        """Handle bill payment flow"""
        session = self.user_sessions[user_id]
        step = session['step']
        
        if step == 1:
            bill_types = {
                1: "Electricity (SEC)", 2: "Water (NWC)", 3: "Gas", 4: "TV Cable",
                5: "Credit Card", 6: "Internet", 7: "Phone", 8: "Insurance",
                9: "Rent", 10: "Tax", 11: "School Fees", 12: "Hospital"
            }
            try:
                choice = int(message)
                if choice not in bill_types:
                    return "❌ Invalid. Reply with number 1-12"
                
                session['data']['bill_type'] = bill_types[choice]
                session['step'] = 2
                return f"""✅ Selected: {bill_types[choice]}

Step 2: Enter account/customer number

Reply with your account number."""
            except:
                return "❌ Invalid. Reply with number 1-12"
        
        elif step == 2:
            session['data']['account_number'] = message
            session['step'] = 3
            return f"""✅ Account: {message}

Fetching bill amount...

Bill Amount: 150 SAR
Due Date: 2024-02-15

Reply 'pay' to proceed or 'cancel'"""
        
        elif step == 3:
            if message.lower() == 'pay':
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ BILL PAID SUCCESSFULLY

{session['data']['bill_type']}
Account: {session['data']['account_number']}
Amount: 150 SAR
Transaction ID: BILL{user_id[:6]}

Receipt sent via SMS.

Need anything else?"""
            else:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return "❌ Payment cancelled.\n\nHow can I help you?"
        
        return self._show_menu()
    
    def _start_banking_services_flow(self, user_id: str) -> str:
        """Start banking services flow"""
        return """BANKING SERVICES

Available services:

1. Account Transfer
2. Account to Wallet
3. Wallet to Account
4. Card Transfer
5. Withdraw
6. Cheque Book
7. Insurance
8. Loan
9. Add Bank Account

Reply with number (1-9) or describe what you need."""
    
    def _handle_banking_services_flow(self, user_id: str, message: str) -> str:
        """Handle banking services"""
        services = {
            1: "Account Transfer - Transfer between your linked accounts",
            2: "Account to Wallet - Add money from bank to wallet",
            3: "Wallet to Account - Send money from wallet to bank",
            4: "Card Transfer - Manage card transactions",
            5: "Withdraw - Withdraw cash from accounts",
            6: "Cheque Book - Request new cheque books",
            7: "Insurance - View and manage insurance",
            8: "Loan - Apply for loans or view existing loans",
            9: "Add Bank Account - Link new bank account"
        }
        
        try:
            choice = int(message)
            if choice in services:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ {services[choice]}

This service is available in the Banking Services section of the app.

To access:
1. Go to Banking section from home menu
2. View your linked bank accounts
3. Tap the service you need

Need help with anything else?"""
        except:
            pass
        
        self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
        return "Please select a valid option (1-9) or describe what you need."
    
    def _start_profile_flow(self, user_id: str) -> str:
        """Start profile management flow"""
        return """PROFILE MANAGEMENT

What would you like to do?

1. Update Profile Details
2. Add/Update Nominee
3. View Account Details
4. View Personal QR Code
5. Complete KYC Verification

Reply with number (1-5)"""
    
    def _handle_profile_flow(self, user_id: str, message: str) -> str:
        """Handle profile management"""
        profile_options = {
            1: "Profile Details - Update personal information",
            2: "Nominee - Add emergency contact/beneficiary",
            3: "Account Details - View verification status and limits",
            4: "Personal QR Code - Share your QR for receiving money",
            5: "KYC Verification - Complete identity verification"
        }
        
        try:
            choice = int(message)
            if choice in profile_options:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ {profile_options[choice]}

To access this:
1. Go to Profile section in app
2. Select the option you need
3. Follow the on-screen instructions

For KYC: Upload ID documents and complete verification.

Need help with anything else?"""
        except:
            pass
        
        self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
        return "Please select a valid option (1-5)."
    
    def _start_security_flow(self, user_id: str) -> str:
        """Start security settings flow"""
        return """SECURITY SETTINGS

What do you need help with?

1. Change Transaction PIN
2. Enable/Disable MFA
3. Reset Forgotten PIN
4. Security Best Practices
5. Report Security Issue

Reply with number (1-5)"""
    
    def _handle_security_flow(self, user_id: str, message: str) -> str:
        """Handle security settings"""
        security_options = {
            1: "Change Transaction PIN",
            2: "Multi-Factor Authentication (MFA)",
            3: "Reset Forgotten PIN",
            4: "Security Best Practices",
            5: "Report Security Issue"
        }
        
        try:
            choice = int(message)
            if choice == 1:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """CHANGE TRANSACTION PIN

Steps:
1. Go to Profile → Security
2. Tap 'Change Transaction PIN'
3. Enter current PIN
4. Enter new 6-digit PIN
5. Confirm new PIN

PIN Requirements:
- 6 digits
- Not sequential (123456)
- Not repeated (111111)

Need anything else?"""
            elif choice == 2:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """MULTI-FACTOR AUTHENTICATION

Available methods:
- SMS OTP (mandatory)
- Email verification
- Biometric (fingerprint/face)
- Security questions

To enable:
1. Go to Profile → Security
2. Enable desired methods
3. Follow setup instructions

Need anything else?"""
            elif choice in security_options:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ {security_options[choice]}

For security assistance, use in-app support.

Need anything else?"""
        except:
            pass
        
        self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
        return "Please select a valid option (1-5)."
    
    def _start_registration_flow(self, user_id: str) -> str:
        """Start registration help flow"""
        return """REGISTRATION HELP

What do you need help with?

1. How to Register
2. Account Type Selection
3. KYC Document Upload
4. Personal Information
5. Address Verification
6. Passcode Setup
7. Registration Issues

Reply with number (1-7)"""
    
    def _handle_registration_flow(self, user_id: str, message: str) -> str:
        """Handle registration help"""
        reg_options = {
            1: "How to Register",
            2: "Account Type Selection",
            3: "KYC Document Upload",
            4: "Personal Information",
            5: "Address Verification",
            6: "Passcode Setup",
            7: "Registration Issues"
        }
        
        try:
            choice = int(message)
            if choice == 1:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """HOW TO REGISTER

Steps:
1. Tap 'Register' on login screen
2. Enter email or mobile number
3. Check for 4-digit OTP
4. Enter OTP in app
5. Accept Privacy Policy
6. Choose account type (Individual/Corporate)
7. Upload ID documents
8. Complete personal details
9. Set passcode
10. Registration complete!

Need help with any specific step?"""
            elif choice == 2:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """ACCOUNT TYPE SELECTION

Individual Account:
- For personal use
- Single user
- Subtypes: General, Student, Senior, Salary

Corporate Account:
- For companies/organizations
- Business transactions
- Multi-user access

Choose based on your usage needs.

Need anything else?"""
            elif choice in reg_options:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ {reg_options[choice]}

For detailed registration help, use in-app support.

Registration usually takes 5-10 minutes.
KYC approval: 24-48 hours.

Need anything else?"""
        except:
            pass
        
        self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
        return "Please select a valid option (1-7)."
    
    def _start_support_flow(self, user_id: str) -> str:
        """Start support contact flow"""
        return """CONTACT SUPPORT

How would you like to get help?

1. Phone Support (24/7)
2. Email Support
3. Live Chat
4. Social Media
5. FAQ/Help Center
6. File Complaint

Reply with number (1-6)"""
    
    def _handle_support_flow(self, user_id: str, message: str) -> str:
        """Handle support contact"""
        support_options = {
            1: "Phone Support",
            2: "Email Support",
            3: "Live Chat",
            4: "Social Media",
            5: "FAQ/Help Center",
            6: "File Complaint"
        }
        
        try:
            choice = int(message)
            if choice == 1:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """📞 PHONE SUPPORT

🕐 Available: 24/7 (including weekends)
🗣️ Languages: Arabic, English
⏱️ Average wait: 2-5 minutes

For faster service, have your:
- Account number
- Transaction ID (if applicable)
- Issue description ready

Need anything else?"""
            elif choice == 2:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """📧 EMAIL SUPPORT

⏱️ Response Time: Within 24 hours
📝 Include: Account details, issue description, screenshots if applicable

For urgent issues, use in-app support.

Need anything else?"""
            elif choice == 3:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return """💬 LIVE CHAT

🕐 Available: 24/7 in app
⚡ Response: Instant
🤖 AI + Human agents

To access:
1. Open ePurse app
2. Go to Support section
3. Tap 'Live Chat'
4. Describe your issue

Chat history is saved for reference.

Need anything else?"""
            elif choice in support_options:
                self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
                return f"""✅ {support_options[choice]}

All support channels available in-app.

We're here to help!

Need anything else?"""
        except:
            pass
        
        self.user_sessions[user_id] = {'state': FlowState.INITIAL, 'data': {}, 'step': 0}
        return "Please select a valid option (1-6)."
