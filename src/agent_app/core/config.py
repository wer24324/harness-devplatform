from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # 模型与 Loop 边界控制
    default_model: str = "gpt-4.1-mini"
    default_max_turns: int = 10
    default_timeout_seconds: float = 60.0

    # 上下文工程保护
    max_tool_output_chars: int = 4000

    # 观测性与监控输出
    service_name: str = "agent-harness-service"
    trace_export_path: str = "logs/agent_traces.jsonl"
    metrics_export_path: str = "logs/agent_metrics.jsonl"
    log_level: str = "INFO"


settings = Settings()
