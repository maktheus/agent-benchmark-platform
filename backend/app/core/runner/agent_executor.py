from typing import Dict, Any, List
import time
import structlog

from app.core.providers import ProviderRegistry
from app.core.agents.tools import ToolRegistry

logger = structlog.get_logger()


class SimpleAgent:
    """Simple agent executor (simplified version of SWE-agent)"""
    
    def __init__(
        self,
        provider,
        system_prompt: str,
        tools: List[str],
        max_steps: int = 50,
        max_cost: float = 10.0
    ):
        self.provider = provider
        self.system_prompt = system_prompt
        self.tool_instances = ToolRegistry.get_tools(tools)
        self.tools_dict = {tool.name: tool for tool in self.tool_instances}
        self.max_steps = max_steps
        self.max_cost = max_cost
    
    async def run(
        self,
        task: Dict[str, Any],
        model: str,
        container
    ) -> Dict[str, Any]:
        """Execute agent on task"""
        start_time = time.time()
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": self._format_task(task)}
        ]
        
        steps = []
        total_cost = 0.0
        patch = ""
        
        for step_num in range(self.max_steps):
            # Check cost limit
            if total_cost >= self.max_cost:
                logger.warning("max_cost_reached", cost=total_cost)
                break
            
            # Get model response
            try:
                response = await self.provider.chat(
                    messages=messages,
                    model=model,
                    tools=[tool.to_function_schema() for tool in self.tool_instances],
                    temperature=0.7
                )
            except Exception as e:
                logger.error("model_call_failed", error=str(e))
                break
            
            # Track cost
            if response.usage:
                # Rough cost estimation (adjust based on model)
                input_tokens = response.usage.get("prompt_tokens", 0)
                output_tokens = response.usage.get("completion_tokens", 0)
                step_cost = (input_tokens * 0.00001) + (output_tokens * 0.00003)
                total_cost += step_cost
            
            # Add assistant message
            if response.content:
                messages.append({"role": "assistant", "content": response.content})
                
                steps.append({
                    "step_number": step_num,
                    "step_type": "thought",
                    "action": None,
                    "input_data": None,
                    "output_data": response.content
                })
            
            # Check if done
            if response.finish_reason == "stop" and not response.tool_calls:
                break
            
            # Execute tool calls
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    tool_name = tool_call["function"]["name"]
                    tool_args = json.loads(tool_call["function"]["arguments"])
                    
                    # Execute tool
                    if tool_name in self.tools_dict:
                        tool = self.tools_dict[tool_name]
                        result = await tool.execute(**tool_args)
                        
                        # Add tool result to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": result
                        })
                        
                        # Track step
                        steps.append({
                            "step_number": step_num,
                            "step_type": "action",
                            "action": tool_name,
                            "input_data": tool_args,
                            "output_data": result
                        })
                        
                        # Check if this is a patch submission
                        if "submit" in tool_name.lower() or "patch" in result.lower():
                            patch = self._extract_patch(messages)
        
        duration = time.time() - start_time
        
        return {
            "steps": steps,
            "total_cost": total_cost,
            "duration": duration,
            "steps_count": len(steps),
            "patch": patch
        }
    
    def _format_task(self, task: Dict[str, Any]) -> str:
        """Format task for agent"""
        return f"""
Task: {task['task_id']}

Problem Statement:
{task['problem_statement']}

Repository: {task['repo']}
Base Commit: {task['base_commit']}

Your goal is to fix this issue. Use the available tools to:
1. Search for relevant files
2. Read the code
3. Make necessary changes
4. Test your changes

When done, provide the final patch.
"""
    
    def _extract_patch(self, messages: List[Dict]) -> str:
        """Extract patch from conversation"""
        # Simple extraction - look for code blocks or diffs
        for msg in reversed(messages):
            if msg.get("role") == "assistant":
                content = msg.get("content", "")
                if "diff" in content.lower() or "```" in content:
                    return content
        return ""


import json  # Add missing import
