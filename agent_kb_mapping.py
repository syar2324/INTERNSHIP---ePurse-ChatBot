"""
Agent KB Mapping - Complaint Category → RAG Query Mapping
Maps complaint categories to optimal RAG queries for better KB retrieval
Now integrated with PostgreSQL Support System
"""

COMPLAINT_RAG_MAPPING = {
    1: {
        "label": "Transaction Failed",
        "rag_query": "Transaction failed in ePurse wallet. Money transfer failed or pending. What to do? Check transaction history, reversal, support steps."
    },
    2: {
        "label": "Money Debited but Not Received", 
        "rag_query": "Money debited but receiver not received in ePurse. Deducted but not credited. Resolution steps, refund timeline, ticket support."
    },
    3: {
        "label": "Sent to Wrong Person",
        "rag_query": "User sent money to wrong person in ePurse. How to handle mistaken transfer, dispute, recovery, complaint raising steps."
    },
    4: {
        "label": "Refund Not Received",
        "rag_query": "Refund not received in ePurse. Recharge refund or bill refund pending. How to track refund status, expected timelines, complaint process."
    },
    5: {
        "label": "Account/Login Issue",
        "rag_query": "Account or login issue in ePurse. Cannot sign in, OTP issues, account locked. Troubleshooting and support steps."
    },
    6: {
        "label": "KYC/Verification Problem",
        "rag_query": "KYC verification problem in ePurse. Pending or rejected verification. Steps to complete KYC, reasons for rejection, resubmission process."
    },
    7: {
        "label": "Bank Account Linking Issue",
        "rag_query": "Bank account linking issue in ePurse. Bank server down. How to link bank, retry steps, troubleshooting, escalation."
    },
    8: {
        "label": "Card/Payment Method Issue",
        "rag_query": "Card or payment method issue in ePurse. Add card failed or card declined. Troubleshooting steps and support guidance."
    },
    9: {
        "label": "Bill Payment Failed",
        "rag_query": "Bill payment failed in ePurse. Electricity/water/telecom bill payment issue. Status check, reversal, retry steps."
    },
    10: {
        "label": "Recharge Failed",
        "rag_query": "Recharge failed in ePurse. STC/Mobily/Zain/Virgin recharge issue. Deducted but failed. Refund and resolution steps."
    },
    11: {
        "label": "Cashback/Offer Not Credited",
        "rag_query": "Cashback or offer not credited in ePurse. How to check eligibility, timeline, transaction proof, raise complaint."
    },
    12: {
        "label": "App Not Working",
        "rag_query": "ePurse app not working. App crashing or not opening. Troubleshooting steps, cache, update app, reinstall, support escalation."
    },
    13: {
        "label": "Security/Fraud Concern",
        "rag_query": "Security or fraud concern in ePurse. Unauthorized transaction. Immediate steps: secure account, change PIN, support escalation."
    },
    14: {
        "label": "Other Issue",
        "rag_query": "General support issue in ePurse. How to raise a ticket, what details are needed, support contact options."
    }
}

def get_rag_query_for_category(category_number: int) -> str:
    """Get optimal RAG query for complaint category"""
    item = COMPLAINT_RAG_MAPPING.get(category_number)
    if not item:
        return "ePurse complaint issue support steps, ticket raising, transaction troubleshooting."
    return item["rag_query"]

def get_category_label(category_number: int) -> str:
    """Get category label for complaint category"""
    item = COMPLAINT_RAG_MAPPING.get(category_number, {})
    return item.get("label", "Other Issue")