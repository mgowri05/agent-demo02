import os
import yaml

from dotenv import dotenv_values
from pydantic_settings import BaseSettings

from agents.utils.logger import logger
from asato.agents.schemas.agent_config import AgentConfig


def get_env(variable):
    return os.getenv(variable) if os.getenv(variable) else dotenv_values().get(variable)


def parse_config_file(config_file_path: str) -> AgentConfig:
    with open(config_file_path, "r") as file:
        raw_config = yaml.safe_load(file)

    # Validate and return the Pydantic model
    return AgentConfig(**raw_config)


# Load agent config file
config_file = os.getenv("AGENT_CONFIG_FILE", "/config/agent.yaml")
if config_file:
    agent_config = parse_config_file(config_file)
    # Use the config as needed
    logger.info("Config file processed and loaded: %s", agent_config)
else:
    raise Exception("AGENT_CONFIG_FILE environment variable is not set")


class Settings(BaseSettings):
    def __init__(self, **kwargs):
        # First try to get from vault/environment variables, then fallback to .env file
        super().__init__(**kwargs)

    SENTRY_DSN: str = get_env("SENTRY_DSN") or None
    AGENT_CONFIG: AgentConfig = agent_config
    SERVICE_NAME: str = "-".join(
        ["AGENT", agent_config.id, os.getenv("HOSTNAME", "-local")]
    )
    TAVILY_API_KEY: str = get_env("TAVILY_API_KEY") or None
