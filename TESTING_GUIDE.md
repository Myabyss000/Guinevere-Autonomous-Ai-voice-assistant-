# Testing Guide for Guinevere Memory System

## Quick Test

Run this in your activated venv to test the memory system:

```powershell
python test_memory.py
```

This will test all memory features:
- ✓ Saving facts
- ✓ Retrieving facts
- ✓ Updating facts
- ✓ Deleting facts
- ✓ Conversation history
- ✓ User preference tracking
- ✓ Clear operations

## Full Voice Agent Test

1. **Start LM Studio** (if not running):
   - Open LM Studio
   - Load a model (e.g., Mistral, Llama, etc.)
   - Start the local server (localhost:1234)

2. **Run Guinevere**:
   ```powershell
   python main.py
   ```

3. **Test Memory Commands**:
   
   **Save Facts:**
   - Say: "Remember my name is Arghya"
   - Say: "My favorite song is Bohemian Rhapsody"
   - Say: "My GitHub username is arghya123"
   
   **Query Facts:**
   - Say: "What do you remember about me?"
   - You should hear: "Your name is Arghya, Your favorite song is..."
   
   **Update Facts:**
   - Say: "Change my favorite song to Stairway to Heaven"
   - Say: "What's my favorite song?" (should say new song)
   
   **Delete Facts:**
   - Say: "Forget my GitHub username"
   - Say: "What do you remember about me?" (should not mention GitHub)
   
   **Clear Memory:**
   - Say: "Clear memory" (clears conversations, keeps facts)
   - Say: "Forget everything permanent" (clears everything)

## Database Inspection

Check the database directly:

```powershell
# Install SQLite browser (if needed)
# Or use command line:
sqlite3 guinevere_memory.db

# View tables
.tables

# View facts
SELECT * FROM permanent_facts;

# View conversations
SELECT * FROM conversation_history;

# Exit
.exit
```

## Restart Test (Most Important!)

1. Say some facts to Guinevere
2. Close Guinevere (say "goodbye" or Ctrl+C)
3. Restart Guinevere (`python main.py`)
4. Say: "What do you remember about me?"
5. **Expected**: Facts are still there, but previous conversations are forgotten

## Troubleshooting

**If facts aren't being saved:**
- Check the console for "Saved fact: ..." logs
- Try explicit commands: "Remember that my name is John"
- Check if `guinevere_memory.db` was created

**If LM Studio connection fails:**
- Ensure LM Studio is running on port 1234
- Check if a model is loaded
- Try accessing http://localhost:1234/v1/models in browser

**If memory system errors:**
- Delete `guinevere_memory.db` to start fresh
- Check Python version (should be 3.11+)
- Verify all packages installed: `pip list`

## Expected Behavior

✅ **Permanent Facts**:
- Name, preferences, credentials
- Survive restarts
- Can be updated or deleted
- Shown to AI in every prompt

✅ **Temporary Conversations**:
- All spoken messages
- Cleared on restart
- Stored in database during session
- Privacy-focused design

✅ **Auto-Detection**:
- "My X is Y" → saves automatically
- "Change X to Y" → updates automatically
- "Forget X" → deletes automatically

## Success Criteria

Your memory system is working if:
1. ✓ Facts persist after restart
2. ✓ Conversations clear after restart
3. ✓ AI remembers what you tell it
4. ✓ Updates and deletes work
5. ✓ "What do you remember" lists all facts

## Next Steps

Once memory is working:
1. Add more fact categories in `_categorize_fact()`
2. Customize detection patterns in `_detect_and_save_fact()`
3. Add fact export/import features
4. Implement fact search
5. Add conversation summaries

---

Happy testing! 🎉
