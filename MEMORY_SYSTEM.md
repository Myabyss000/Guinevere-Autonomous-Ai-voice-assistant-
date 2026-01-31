# Guinevere Memory System Documentation

## Overview
Guinevere now has a **two-tier persistent memory system** using SQLite database:

1. **Permanent Facts** - Survive restarts (name, preferences, credentials)
2. **Temporary Conversations** - Cleared on each restart for privacy

## Features

### ✨ Automatic Fact Detection
The AI automatically detects when you want to save, update, or delete facts:

**Save Facts:**
- "Remember my name is John"
- "My favorite song is Bohemian Rhapsody"
- "Call me Alex"
- "My GitHub username is arghya123"

**Update Facts:**
- "Change my favorite song to Stairway to Heaven"
- "Update my name to John Smith"
- "My favorite color is now blue"

**Delete Facts:**
- "Forget my favorite song"
- "Delete my GitHub username"
- "Remove my email"

### 🗂️ Fact Categories
Facts are automatically categorized:
- **Personal**: name, age, birthday, location, city, country
- **Preferences**: favorite song, favorite color, likes, preferences
- **Credentials**: username, email, GitHub, account info

### 💬 Conversation History
- All conversations are saved to the database
- Cleared automatically on restart for privacy
- Permanent facts are preserved across restarts

### 🎤 Voice Commands

**Query Facts:**
- "What do you remember about me?"
- "Show my facts"
- "List facts"

**Clear Memory:**
- "Clear memory" - Clears conversations, keeps facts
- "Forget everything permanent" - Clears EVERYTHING including facts
- "Reset memory completely" - Full reset

## Database Structure

### Location
`guinevere_memory.db` (created automatically in project folder)

### Tables

**1. permanent_facts**
```sql
category TEXT    -- personal, preferences, credentials
key TEXT         -- name, favorite_song, github_username
value TEXT       -- John, Stairway to Heaven, arghya123
created_at TEXT  -- timestamp
```

**2. conversation_history**
```sql
role TEXT        -- user, assistant
content TEXT     -- message content
timestamp TEXT   -- when message was sent
```

**3. user_preferences**
```sql
preference TEXT  -- tracks commonly used features
count INTEGER    -- usage frequency
```

## Examples

### Example 1: Saving Personal Info
```
You: "Remember my name is Arghya"
AI: "Got it, I'll remember your name is Arghya"
```

Database: `personal/name = Arghya`

### Example 2: Updating Facts
```
You: "My favorite song is Bohemian Rhapsody"
AI: "I'll remember that Bohemian Rhapsody is your favorite song"

[Later...]
You: "Change my favorite song to Stairway to Heaven"
AI: "Updated! Your favorite song is now Stairway to Heaven"
```

Database: `preferences/favorite_song = Stairway to Heaven` (overwritten)

### Example 3: Querying Memory
```
You: "What do you remember about me?"
AI: "Here's what I remember: Your name is Arghya, Your favorite song is Stairway to Heaven"
```

### Example 4: Deleting Facts
```
You: "Forget my favorite song"
AI: "Done, I've forgotten your favorite song"
```

Database: `preferences/favorite_song` deleted

## Code Architecture

### Files
- `memory_manager.py` - SQLite memory manager class
- `voice_agent.py` - Voice agent with integrated memory

### Key Methods

**MemoryManager Class:**
```python
save_fact(category, key, value)        # Save/update fact
get_fact(category, key)                # Retrieve fact
delete_fact(category, key)             # Delete fact
get_all_facts()                        # Get all saved facts
clear_all_facts()                      # Delete all facts

add_message(role, content)             # Save conversation
get_conversation_history(limit)        # Get recent messages
clear_conversation_history()           # Clear conversations

get_facts_as_context()                 # Format facts for AI prompt
```

**VoiceAgent Methods:**
```python
_detect_and_save_fact(text)           # Auto-detect fact commands
_categorize_fact(key)                 # Categorize facts
```

## How It Works

### 1. Startup
- Memory manager initializes SQLite database
- Conversation history is CLEARED (privacy)
- Permanent facts are LOADED
- Facts are injected into AI's system prompt

### 2. During Conversation
- User message is analyzed for fact commands
- Facts are automatically saved/updated/deleted
- Conversations are saved to database
- AI receives updated facts context before responding

### 3. Shutdown & Restart
- Conversations are cleared
- Permanent facts persist
- Next startup loads facts into AI context

## Privacy & Security

✅ **Private**: All data stored locally in SQLite database
✅ **Secure**: No cloud sync, no external access
✅ **Temporary Conversations**: Auto-cleared on restart
✅ **Permanent Facts**: Only what you explicitly tell it to remember
✅ **Full Control**: You can view, update, or delete any fact anytime

## Advanced Usage

### Direct Database Access
You can view the database with any SQLite browser:
```bash
sqlite3 guinevere_memory.db
.tables
SELECT * FROM permanent_facts;
SELECT * FROM conversation_history;
```

### Customizing Categories
Edit `_categorize_fact()` in `voice_agent.py` to add custom categories.

### Changing Clear Behavior
Modify the startup code in `__init__()` to change what gets cleared.

## Troubleshooting

**Problem**: Facts not being saved
- Check console logs for "Saved fact: ..." messages
- Ensure your phrasing matches detection patterns
- Try explicit commands: "Remember that my X is Y"

**Problem**: Database locked error
- Close any SQLite browser tools
- Ensure only one Guinevere instance is running

**Problem**: Old facts not loading
- Check if `guinevere_memory.db` exists in project folder
- Verify database is not corrupted

## Future Enhancements

Potential improvements:
- Export/import facts to JSON
- Fact expiration dates
- Fact importance ratings
- Natural language queries ("When did I tell you my name?")
- Fact versioning/history
- Context-aware fact suggestions

---

**Created**: For Arghya's Guinevere AI Assistant
**Version**: 1.0.0
**Database**: SQLite3
**Python**: 3.11+
