import pytest
from unittest.mock import MagicMock
from app.core.agents.factory import AgentFactory
from app.core.runner.agent_executor import SimpleAgent
from app.core.agents.swe_agent_engine import SWEAgentEngine

def test_agent_factory_create_simple_agent():
    # Arrange
    provider = MagicMock()
    policy_type = "react"
    system_prompt = "You are a test agent"
    tools = ["search_file", "edit_file"]
    policy_config = {"max_steps": 10, "max_cost": 5.0}
    
    # Act
    agent = AgentFactory.create(
        policy_type=policy_type,
        provider=provider,
        system_prompt=system_prompt,
        tools=tools,
        policy_config=policy_config
    )
    
    # Assert
    assert isinstance(agent, SimpleAgent)
    assert agent.system_prompt == system_prompt
    assert agent.max_steps == 10
    assert agent.max_cost == 5.0

def test_agent_factory_create_swe_agent_stub():
    # Arrange
    provider = MagicMock()
    policy_type = "swe-agent"
    system_prompt = "You are a SOTA agent"
    tools = ["all"]
    policy_config = {}
    
    # Act
    agent = AgentFactory.create(
        policy_type=policy_type,
        provider=provider,
        system_prompt=system_prompt,
        tools=tools,
        policy_config=policy_config
    )
    
    # Assert
    assert isinstance(agent, SWEAgentEngine)
    assert agent.system_prompt == system_prompt

def test_agent_factory_invalid_type():
    # Arrange
    provider = MagicMock()
    policy_type = "unknown_engine"
    
    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        AgentFactory.create(
            policy_type=policy_type,
            provider=provider,
            system_prompt="",
            tools=[],
            policy_config={}
        )
    assert "Unsupported policy type: unknown_engine" in str(excinfo.value)
