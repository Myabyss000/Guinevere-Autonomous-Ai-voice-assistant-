"""
Guinevere Memory Manager
SQLite-based persistent memory system with facts and conversation tracking
"""

import sqlite3
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Tuple

logger = logging.getLogger(__name__)


class MemoryManager:
    """Manages persistent facts and temporary conversations"""
    
    def __init__(self, db_path: str = "guinevere_memory.db", clear_on_startup: bool = True):
        """
        Initialize memory manager
        
        Args:
            db_path: Path to database file
            clear_on_startup: Whether to clear conversations on startup (default: True for privacy)
        """
        self.db_path = Path(db_path)
        self.clear_on_startup = clear_on_startup
        self.conn = None
        self.initialize_database()
    
    def initialize_database(self):
        """Create database tables if they don't exist"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = self.conn.cursor()
            
            # Permanent facts table (survives restarts)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS permanent_facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(category, key)
                )
            """)
            
            # Conversation history table (cleared on startup)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User preferences table (usage patterns)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    preference_type TEXT NOT NULL,
                    preference_key TEXT NOT NULL,
                    preference_value TEXT NOT NULL,
                    usage_count INTEGER DEFAULT 1,
                    last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(preference_type, preference_key)
                )
            """)
            
            self.conn.commit()
            logger.info("Memory database initialized successfully")
            
            # Clear conversation history on startup (for privacy)
            if self.clear_on_startup:
                self.clear_conversation_history()
                logger.info("Conversation history cleared (fresh session)")
            else:
                logger.info("Preserving existing conversation history")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    # ==================== PERMANENT FACTS ====================
    
    def save_fact(self, category: str, key: str, value: str) -> bool:
        """
        Save or update a permanent fact
        
        Args:
            category: Type of fact (personal, preferences, credentials, etc.)
            key: Fact identifier (name, github_username, favorite_song, etc.)
            value: Fact value
            
        Returns:
            True if successful
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO permanent_facts (category, key, value, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(category, key) 
                DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
            """, (category, key, value))
            self.conn.commit()
            logger.info(f"Saved fact: {category}.{key} = {value}")
            return True
        except Exception as e:
            logger.error(f"Error saving fact: {e}")
            return False
    
    def get_fact(self, category: str, key: str) -> Optional[str]:
        """Get a specific fact"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT value FROM permanent_facts
                WHERE category = ? AND key = ?
            """, (category, key))
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting fact: {e}")
            return None
    
    def delete_fact(self, category: str, key: str) -> bool:
        """Delete a specific fact"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                DELETE FROM permanent_facts
                WHERE category = ? AND key = ?
            """, (category, key))
            self.conn.commit()
            logger.info(f"Deleted fact: {category}.{key}")
            return True
        except Exception as e:
            logger.error(f"Error deleting fact: {e}")
            return False
    
    def get_all_facts(self) -> List[Dict]:
        """Get all permanent facts"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT category, key, value, created_at, updated_at
                FROM permanent_facts
                ORDER BY category, key
            """)
            facts = []
            for row in cursor.fetchall():
                facts.append({
                    'category': row[0],
                    'key': row[1],
                    'value': row[2],
                    'created_at': row[3],
                    'updated_at': row[4]
                })
            return facts
        except Exception as e:
            logger.error(f"Error getting all facts: {e}")
            return []
    
    def clear_all_facts(self) -> bool:
        """Clear all permanent facts"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM permanent_facts")
            self.conn.commit()
            logger.info("Cleared all permanent facts")
            return True
        except Exception as e:
            logger.error(f"Error clearing facts: {e}")
            return False
    
    # ==================== CONVERSATION HISTORY ====================
    
    def add_message(self, role: str, content: str) -> bool:
        """Add a message to conversation history"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO conversation_history (role, content)
                VALUES (?, ?)
            """, (role, content))
            self.conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error adding message: {e}")
            return False
    
    def get_conversation_history(self, limit: int = 100) -> List[Dict]:
        """Get recent conversation history"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT role, content, timestamp
                FROM conversation_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))
            messages = []
            for row in reversed(cursor.fetchall()):
                messages.append({
                    'role': row[0],
                    'content': row[1],
                    'timestamp': row[2]
                })
            return messages
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def clear_conversation_history(self) -> bool:
        """Clear all conversation history (called on startup)"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM conversation_history")
            self.conn.commit()
            logger.info("Cleared conversation history (fresh session)")
            return True
        except Exception as e:
            logger.error(f"Error clearing conversation history: {e}")
            return False
    
    # ==================== USER PREFERENCES ====================
    
    def track_preference(self, pref_type: str, pref_key: str, pref_value: str) -> bool:
        """Track user preferences and usage patterns"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO user_preferences (preference_type, preference_key, preference_value)
                VALUES (?, ?, ?)
                ON CONFLICT(preference_type, preference_key)
                DO UPDATE SET 
                    usage_count = usage_count + 1,
                    last_used = CURRENT_TIMESTAMP
            """, (pref_type, pref_key, pref_value))
            self.conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error tracking preference: {e}")
            return False
    
    def get_top_preferences(self, pref_type: str, limit: int = 5) -> List[Tuple]:
        """Get most used preferences"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT preference_key, preference_value, usage_count
                FROM user_preferences
                WHERE preference_type = ?
                ORDER BY usage_count DESC
                LIMIT ?
            """, (pref_type, limit))
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error getting preferences: {e}")
            return []
    
    # ==================== UTILITY ====================
    
    def get_facts_as_context(self) -> str:
        """Format all facts as context for AI"""
        facts = self.get_all_facts()
        if not facts:
            return ""
        
        context = "\n\n=== PERMANENT FACTS (What I remember about you) ===\n"
        current_category = None
        
        for fact in facts:
            if fact['category'] != current_category:
                current_category = fact['category']
                context += f"\n{current_category.upper()}:\n"
            context += f"  - {fact['key']}: {fact['value']}\n"
        
        return context
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Memory database connection closed")
