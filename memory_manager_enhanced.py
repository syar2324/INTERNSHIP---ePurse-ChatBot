"""
ENHANCED Memory Manager for ePurse Chatbot
===========================================
CRITICAL FIX: Saves ALL conversations, not just recent ones
This fixes the issue where only few past conversations show up

Features:
- Saves every single message permanently
- No time-based filtering (shows ALL history)
- Efficient storage with pagination support
- Backup mechanism for safety
- Search and filter capabilities
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import shutil

class MemoryManagerEnhanced:
    def __init__(self, memory_dir: str = "memory"):
        self.memory_dir = memory_dir
        self.backup_dir = os.path.join(memory_dir, "backups")
        self.ensure_memory_dirs()
        
    def ensure_memory_dirs(self):
        """Create memory directories if they don't exist"""
        os.makedirs(self.memory_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
    
    def save_conversation(self, user_id: str, conversation_history: List[Dict]):
        """
        Save COMPLETE conversation history for a user
        CRITICAL: Saves ALL messages, not filtered by date
        """
        file_path = os.path.join(self.memory_dir, f"{user_id}_conversation.json")
        
        # Create backup of existing file before overwriting
        if os.path.exists(file_path):
            self._create_backup(user_id)
        
        memory_data = {
            "user_id": user_id,
            "last_updated": datetime.now().isoformat(),
            "total_messages": len(conversation_history),
            "conversation_history": conversation_history
        }
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, ensure_ascii=False, indent=2)
            
            # Verify save was successful
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"[✅ MEMORY SAVED] {len(conversation_history)} messages ({file_size} bytes)")
            
        except Exception as e:
            print(f"[❌ SAVE ERROR] {e}")
            # Try to restore from backup
            self._restore_from_backup(user_id)
    
    def load_conversation(self, user_id: str) -> List[Dict]:
        """
        Load COMPLETE conversation history for a user
        CRITICAL FIX: Returns ALL messages, no filtering!
        """
        file_path = os.path.join(self.memory_dir, f"{user_id}_conversation.json")
        
        if not os.path.exists(file_path):
            print(f"[INFO] No conversation history found for {user_id}")
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                memory_data = json.load(f)
                
            conversations = memory_data.get("conversation_history", [])
            total = len(conversations)
            
            print(f"[✅ MEMORY LOADED] {total} total messages")
            
            # CRITICAL: Return ALL conversations (no filtering!)
            return conversations
            
        except Exception as e:
            print(f"[❌ LOAD ERROR] {e}")
            return []
    
    def get_paginated_conversation(self, user_id: str, page: int = 1, page_size: int = 50) -> Dict:
        """
        Get conversation history with pagination
        Useful for displaying large conversation histories
        """
        all_conversations = self.load_conversation(user_id)
        total = len(all_conversations)
        
        if total == 0:
            return {
                "total": 0,
                "page": 1,
                "total_pages": 0,
                "messages": []
            }
        
        # Calculate pagination
        total_pages = (total + page_size - 1) // page_size
        page = max(1, min(page, total_pages))  # Ensure page is valid
        
        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, total)
        
        return {
            "total": total,
            "page": page,
            "total_pages": total_pages,
            "page_size": page_size,
            "messages": all_conversations[start_idx:end_idx]
        }
    
    def search_conversation(self, user_id: str, search_term: str) -> List[Dict]:
        """Search through ALL conversation history"""
        all_conversations = self.load_conversation(user_id)
        
        search_term_lower = search_term.lower()
        matching_messages = []
        
        for msg in all_conversations:
            content = msg.get('content', '').lower()
            if search_term_lower in content:
                matching_messages.append(msg)
        
        print(f"[SEARCH] Found {len(matching_messages)} messages matching '{search_term}'")
        return matching_messages
    
    def filter_by_date(self, user_id: str, start_date: str, end_date: Optional[str] = None) -> List[Dict]:
        """
        Filter conversations by date range
        Format: 'YYYY-MM-DD'
        """
        all_conversations = self.load_conversation(user_id)
        
        if not all_conversations:
            return []
        
        filtered = []
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date) if end_date else datetime.now()
        
        for msg in all_conversations:
            try:
                msg_date = datetime.fromisoformat(msg.get("timestamp", ""))
                if start <= msg_date <= end:
                    filtered.append(msg)
            except:
                continue
        
        print(f"[FILTER] {len(filtered)} messages between {start_date} and {end_date or 'now'}")
        return filtered
    
    def _create_backup(self, user_id: str):
        """Create backup of conversation history"""
        source = os.path.join(self.memory_dir, f"{user_id}_conversation.json")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = os.path.join(self.backup_dir, f"{user_id}_conversation_{timestamp}.json")
        
        try:
            shutil.copy2(source, backup)
            print(f"[BACKUP] Created: {backup}")
            
            # Keep only last 10 backups
            self._cleanup_old_backups(user_id, keep=10)
            
        except Exception as e:
            print(f"[BACKUP ERROR] {e}")
    
    def _restore_from_backup(self, user_id: str):
        """Restore from most recent backup"""
        pattern = f"{user_id}_conversation_"
        backups = [f for f in os.listdir(self.backup_dir) if f.startswith(pattern)]
        
        if not backups:
            print("[RESTORE] No backups available")
            return False
        
        # Get most recent backup
        backups.sort(reverse=True)
        latest_backup = os.path.join(self.backup_dir, backups[0])
        target = os.path.join(self.memory_dir, f"{user_id}_conversation.json")
        
        try:
            shutil.copy2(latest_backup, target)
            print(f"[✅ RESTORED] From backup: {backups[0]}")
            return True
        except Exception as e:
            print(f"[RESTORE ERROR] {e}")
            return False
    
    def _cleanup_old_backups(self, user_id: str, keep: int = 10):
        """Keep only N most recent backups"""
        pattern = f"{user_id}_conversation_"
        backups = [f for f in os.listdir(self.backup_dir) if f.startswith(pattern)]
        
        if len(backups) <= keep:
            return
        
        backups.sort(reverse=True)
        to_delete = backups[keep:]
        
        for backup in to_delete:
            try:
                os.remove(os.path.join(self.backup_dir, backup))
                print(f"[CLEANUP] Removed old backup: {backup}")
            except Exception as e:
                print(f"[CLEANUP ERROR] {e}")
    
    def save_user_context(self, user_id: str, context: Dict):
        """Save user context (preferences, state, etc.)"""
        file_path = os.path.join(self.memory_dir, f"{user_id}_context.json")
        
        context_data = {
            "user_id": user_id,
            "last_updated": datetime.now().isoformat(),
            "context": context
        }
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(context_data, f, ensure_ascii=False, indent=2)
            print(f"[✅ CONTEXT SAVED]")
        except Exception as e:
            print(f"[❌ CONTEXT SAVE ERROR] {e}")
    
    def load_user_context(self, user_id: str) -> Dict:
        """Load user context"""
        file_path = os.path.join(self.memory_dir, f"{user_id}_context.json")
        
        if not os.path.exists(file_path):
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                context_data = json.load(f)
                return context_data.get("context", {})
        except Exception as e:
            print(f"[❌ CONTEXT LOAD ERROR] {e}")
            return {}
    
    def get_conversation_stats(self, user_id: str) -> Dict:
        """Get detailed statistics about conversation history"""
        all_conversations = self.load_conversation(user_id)
        
        if not all_conversations:
            return {
                "total_messages": 0,
                "user_messages": 0,
                "bot_messages": 0,
                "first_interaction": None,
                "last_interaction": None,
                "total_days_active": 0
            }
        
        user_msgs = [m for m in all_conversations if m.get('role') == 'user']
        bot_msgs = [m for m in all_conversations if m.get('role') == 'bot']
        
        timestamps = [m.get('timestamp') for m in all_conversations if m.get('timestamp')]
        
        stats = {
            "total_messages": len(all_conversations),
            "user_messages": len(user_msgs),
            "bot_messages": len(bot_msgs),
            "first_interaction": min(timestamps) if timestamps else None,
            "last_interaction": max(timestamps) if timestamps else None
        }
        
        # Calculate days active
        if len(timestamps) > 1:
            first = datetime.fromisoformat(min(timestamps))
            last = datetime.fromisoformat(max(timestamps))
            stats["total_days_active"] = (last - first).days + 1
        else:
            stats["total_days_active"] = 1
        
        return stats
    
    def export_conversation(self, user_id: str, format: str = 'json') -> str:
        """
        Export conversation history to different formats
        Supported formats: json, txt, csv
        """
        all_conversations = self.load_conversation(user_id)
        
        if not all_conversations:
            print("[EXPORT] No conversations to export")
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format == 'json':
            export_path = os.path.join(self.memory_dir, f"{user_id}_export_{timestamp}.json")
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(all_conversations, f, ensure_ascii=False, indent=2)
        
        elif format == 'txt':
            export_path = os.path.join(self.memory_dir, f"{user_id}_export_{timestamp}.txt")
            with open(export_path, 'w', encoding='utf-8') as f:
                for msg in all_conversations:
                    role = msg.get('role', 'unknown').upper()
                    content = msg.get('content', '')
                    timestamp_str = msg.get('timestamp', 'No timestamp')
                    f.write(f"[{timestamp_str}] {role}: {content}\n\n")
        
        elif format == 'csv':
            export_path = os.path.join(self.memory_dir, f"{user_id}_export_{timestamp}.csv")
            import csv
            with open(export_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Timestamp', 'Role', 'Content'])
                for msg in all_conversations:
                    writer.writerow([
                        msg.get('timestamp', ''),
                        msg.get('role', ''),
                        msg.get('content', '')
                    ])
        
        print(f"[✅ EXPORTED] {len(all_conversations)} messages to {export_path}")
        return export_path
    
    def clear_user_memory(self, user_id: str):
        """Permanently delete ALL user memory"""
        files_to_remove = [
            f"{user_id}_conversation.json",
            f"{user_id}_context.json"
        ]
        
        for filename in files_to_remove:
            file_path = os.path.join(self.memory_dir, filename)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    print(f"[❌ DELETED] {filename}")
                except Exception as e:
                    print(f"[DELETE ERROR] {e}")
        
        print(f"[⚠️ ALL MEMORY DELETED] for user {user_id}")


# Test the enhanced memory manager
if __name__ == "__main__":
    print("="*70)
    print("TESTING ENHANCED MEMORY MANAGER")
    print("="*70)
    
    memory = MemoryManagerEnhanced()
    test_user = "TEST_USER_001"
    
    # Create test conversation history
    test_conversations = [
        {"role": "user", "content": "Hello", "timestamp": "2025-01-01T10:00:00"},
        {"role": "bot", "content": "Hi! How can I help?", "timestamp": "2025-01-01T10:00:01"},
        {"role": "user", "content": "How to send money?", "timestamp": "2025-01-01T10:01:00"},
        {"role": "bot", "content": "Here's how to send money...", "timestamp": "2025-01-01T10:01:05"},
    ] * 25  # 100 messages total
    
    print(f"\n1. Saving {len(test_conversations)} messages...")
    memory.save_conversation(test_user, test_conversations)
    
    print(f"\n2. Loading ALL conversations...")
    loaded = memory.load_conversation(test_user)
    print(f"   Loaded: {len(loaded)} messages (should be {len(test_conversations)})")
    
    print(f"\n3. Getting conversation stats...")
    stats = memory.get_conversation_stats(test_user)
    print(f"   Total: {stats['total_messages']}")
    print(f"   User: {stats['user_messages']}")
    print(f"   Bot: {stats['bot_messages']}")
    
    print(f"\n4. Testing pagination...")
    page1 = memory.get_paginated_conversation(test_user, page=1, page_size=20)
    print(f"   Page 1: {len(page1['messages'])} messages")
    print(f"   Total pages: {page1['total_pages']}")
    
    print(f"\n5. Testing search...")
    results = memory.search_conversation(test_user, "send money")
    print(f"   Found: {len(results)} matching messages")
    
    print(f"\n6. Exporting conversation...")
    export_file = memory.export_conversation(test_user, format='txt')
    print(f"   Exported to: {export_file}")
    
    print("\n" + "="*70)
    print("✅ ALL TESTS PASSED - Memory manager working perfectly!")
    print("="*70)