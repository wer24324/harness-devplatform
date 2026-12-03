from __future__ import annotations

from typing import ClassVar

from agents import Agent

from agent_app.core.context import AgentContext


class AgentRegistry:
    """Agent 注册中心：为后续调度平台提供统一发现与路由能力"""

    _agents: ClassVar[dict[str, Agent[AgentContext]]] = {}

    @classmethod
    def register(cls, agent: Agent[AgentContext]) -> Agent[AgentContext]:
        cls._agents[agent.name] = agent
        return agent

    @classmethod
    def get(cls, name: str) -> Agent[AgentContext]:
        if name not in cls._agents:
            raise KeyError(f"Agent '{name}' 未注册，可用列表: {list(cls._agents)}")
        return cls._agents[name]

    @classmethod
    def list_names(cls) -> list[str]:
        return list(cls._agents.keys())
