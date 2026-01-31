"""
Guinevere Autonomous Agent
Handles background cognitive loops and multi-step tasks
"""

import asyncio
import logging
import json
import traceback
from typing import List, Dict, Optional
from datetime import datetime

from automation import DesktopAutomation

logger = logging.getLogger(__name__)

class GuinevereAutonomousAgent:
    """
    Autonomous agent that executes multi-step goals in a background loop
    """
    
    def __init__(self, voice_agent):
        self.voice_agent = voice_agent
        self.automation = DesktopAutomation()
        
        # State
        self.is_running = False
        self.current_goal = None
        self.memory_context = []
        self.loop_task = None
        
        # Tools definition for LLM
        self.tools_def = [
            {
                "name": "web_search",
                "description": "Search the web using DuckDuckGo and get text summaries of results. Use this to research topics.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "read_webpage",
                "description": "Fetch and read the text content of a webpage URL. Use after web_search to get more details.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "Full URL to read"}
                    },
                    "required": ["url"]
                }
            },
            {
                "name": "think",
                "description": "Take a moment to reason and plan. Use this to organize your thoughts before acting.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "reasoning": {"type": "string", "description": "Your reasoning and analysis"}
                    },
                    "required": ["reasoning"]
                }
            },
            {
                "name": "read_file",
                "description": "Read contents of a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Path to the file"}
                    },
                    "required": ["file_path"]
                }
            },
            {
                "name": "write_file",
                "description": "Write content to a file (creates if not exists). Use to save research results.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Path to file"},
                        "content": {"type": "string", "description": "Content to write"}
                    },
                    "required": ["file_path", "content"]
                }
            },
            {
                "name": "list_directory",
                "description": "List files in a directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "dir_path": {"type": "string", "description": "Directory path (default: .)"}
                    }
                }
            },
            {
                "name": "speak_to_user",
                "description": "Say something to the user. Use for updates or asking questions.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "message": {"type": "string", "description": "Message to speak"}
                    },
                    "required": ["message"]
                }
            },
            {
                "name": "task_complete",
                "description": "Call this when the main goal is fully completed. Summarize what you learned.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "final_result": {"type": "string", "description": "Summary of findings and what was accomplished"}
                    },
                    "required": ["final_result"]
                }
            }
        ]
        
    async def start_goal(self, goal: str):
        """Start a new autonomous goal"""
        if self.is_running:
            return "I'm already working on a task. Say 'stop' to cancel it first."
            
        self.current_goal = goal
        self.is_running = True
        self.memory_context = []
        
        # Notify user
        await self.voice_agent.speak(f"Starting autonomous task: {goal}")
        
        # Start background loop
        self.loop_task = asyncio.create_task(self._cognitive_loop())
        return f"Started task: {goal}"

    async def stop(self):
        """Stop current autonomous task"""
        if not self.is_running:
            return
            
        self.is_running = False
        if self.loop_task:
            self.loop_task.cancel()
            try:
                await self.loop_task
            except asyncio.CancelledError:
                pass
            self.loop_task = None
            
        self.current_goal = None
        logger.info("Autonomous agent stopped")

    async def _cognitive_loop(self):
        """Main thinking loop"""
        logger.info(f"Starting cognitive loop for: {self.current_goal}")
        
        step_count = 0
        max_steps = 15  # Safety limit
        
        try:
            while self.is_running:
                if step_count >= max_steps:
                    await self.voice_agent.speak("I'm stopping the task because it's taking too many steps.")
                    break
                    
                step_count += 1
                
                # 1. Construct Prompt
                prompt = self._construct_system_prompt()
                
                # 2. Call LLM
                response_text = await self._call_llm(prompt)
                logger.info(f"LLM Response: {response_text}")
                
                # 3. Parse Action
                try:
                    action_data = self._parse_json_action(response_text)
                except Exception as e:
                    logger.error(f"JSON Parse Error: {e}")
                    self.memory_context.append(f"System: Error parsing your JSON response. Please respond with VALID JSON only. Error: {str(e)}")
                    continue

                if not action_data:
                    self.memory_context.append("System: I didn't verify a valid tool call in JSON. Please try again.")
                    continue
                    
                tool_name = action_data.get("tool") or action_data.get("function")
                params = action_data.get("parameters") or action_data.get("args") or {}
                thought = action_data.get("thought", "")
                
                logger.info(f"Step {step_count} Action: {tool_name} Params: {params}")
                
                # 4. Execute Action
                if tool_name == "task_complete":
                    final_res = params.get("final_result", "Done")
                    await self.voice_agent.speak(f"Task complete. {final_res}")
                    break
                    
                result = await self._execute_tool(tool_name, params)
                
                # 5. Update Context
                self.memory_context.append(f"Step {step_count}: Thought: {thought}\nAction: {tool_name}({params})\nResult: {result}")
                
                # Brief pause between steps
                await asyncio.sleep(1)
                
        except asyncio.CancelledError:
            logger.info("Cognitive loop cancelled")
        except Exception as e:
            logger.error(f"Cognitive loop error: {e}", exc_info=True)
            await self.voice_agent.speak(f"I encountered an error in my autonomous loop: {str(e)}")
        finally:
            self.is_running = False
            self.current_goal = None

    def _construct_system_prompt(self) -> str:
        """Build the prompt with tools and history"""
        tools_json = json.dumps(self.tools_def, indent=2)
        
        history_str = "\n".join(self.memory_context[-8:])  # Keep last 8 steps for better context
        
        return f"""You are Guinevere's Autonomous Research Brain. You are an intelligent agent that can research topics, gather information, and complete complex tasks.

CURRENT GOAL: {self.current_goal}

AVAILABLE TOOLS:
{tools_json}

RESEARCH STRATEGY:
1. Use 'think' first to plan your approach
2. Use 'web_search' to find relevant information
3. Use 'read_webpage' to get detailed content from specific URLs
4. Use 'speak_to_user' to share important findings or ask questions
5. Use 'write_file' to save research results
6. Use 'task_complete' when you have fully answered the question or completed the goal

RESPONSE FORMAT - You MUST respond with ONLY valid JSON like this:
{{
  "thought": "My reasoning about what to do next and why",
  "tool": "tool_name",
  "parameters": {{ "param": "value" }}
}}

IMPORTANT RULES:
- Always include a "thought" explaining your reasoning
- Choose ONE tool per response
- Be thorough - gather multiple sources before concluding
- Summarize your findings in task_complete
- Output ONLY the JSON, nothing else

HISTORY OF PREVIOUS STEPS:
{history_str if history_str else "No previous steps yet."}

YOUR NEXT ACTION (respond with JSON only):
"""

    async def _call_llm(self, prompt: str) -> str:
        """Call the LM Studio API"""
        # We use the client from voice_agent (which is already configured)
        try:
            response = self.voice_agent.client.chat.completions.create(
                model=self.voice_agent.lm_studio_model,
                messages=[
                    {"role": "system", "content": "You are a helpful AI research assistant. You MUST respond with ONLY valid JSON. No other text."}, 
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=800  # Increased for detailed research responses
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"LLM Call failed: {e}")

    def _parse_json_action(self, text: str) -> Optional[Dict]:
        """Extract JSON from response"""
        # Try to find JSON block if wrapped in markdown
        import re
        match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
        if match:
            text = match.group(1)
        elif text.strip().startswith('```'):
             # Fallback for generic code blocks
            match = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
            if match:
                text = match.group(1)
        
        # Try to find raw JSON object
        if not text.strip().startswith('{'):
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                text = match.group(0)
                
        return json.loads(text)

    async def _execute_tool(self, name: str, params: Dict) -> str:
        """Run the actual tool"""
        try:
            if name == "web_search" or name == "google_search_text":
                query = params.get("query", "")
                logger.info(f"Executing web search: {query}")
                return self.automation.web_search(query)
            
            elif name == "read_webpage":
                url = params.get("url", "")
                logger.info(f"Reading webpage: {url}")
                return self.automation.read_webpage(url)
            
            elif name == "think":
                reasoning = params.get("reasoning", "")
                logger.info(f"Agent thinking: {reasoning}")
                return f"Thought recorded: {reasoning}"
            
            elif name == "speak_to_user":
                message = params.get("message", "")
                await self.voice_agent.speak(message)
                return f"Spoke to user: {message}"
            
            elif name == "read_file":
                return self.automation.read_file(params.get("file_path"))
            
            elif name == "write_file":
                return self.automation.write_file(params.get("file_path"), params.get("content"))
            
            elif name == "list_directory":
                return self.automation.list_directory(params.get("dir_path", "."))
            
            else:
                return f"Error: Unknown tool '{name}'"
        except Exception as e:
            logger.error(f"Tool execution error: {e}", exc_info=True)
            return f"Tool Execution Error: {e}"
