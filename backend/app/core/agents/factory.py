from typing import Any, Dict, List
import structlog

from app.core.runner.agent_executor import SimpleAgent
# Placeholder for future engines
from app.core.agents.swe_agent_engine import SWEAgentEngine

logger = structlog.get_logger()

class AgentFactory:
    """Factory for creating agent instances based on engine/policy type"""
    
    @staticmethod
    def create(
        policy_type: str,
        provider: Any,
        system_prompt: str,
        tools: List[str],
        policy_config: Dict[str, Any]
    ) -> Any:
        """
        Create an agent instance.
        
        Args:
            policy_type: The engine/policy type (e.g., 'react', 'swe-agent')
            provider: The model provider instance
            system_prompt: The system prompt to use
            tools: List of tool names
            policy_config: Configuration dictionary for the policy
        """
        logger.info("creating_agent", policy_type=policy_type)
        
        # Currently, all standard policies use SimpleAgent
        if policy_type in ["react", "plan_execute", "reflection", "simple"]:
            return SimpleAgent(
                provider=provider,
                system_prompt=system_prompt,
                tools=tools,
                max_steps=policy_config.get("max_steps", 50),
                max_cost=policy_config.get("max_cost", 10.0)
            )
        
        elif policy_type == "swe-agent":
            return SWEAgentEngine(
                provider=provider,
                system_prompt=system_prompt,
                tools=tools,
                **policy_config
            )
        
        else:
            logger.error("unsupported_policy_type", policy_type=policy_type)
            raise ValueError(f"Unsupported policy type: {policy_type}")
