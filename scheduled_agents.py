import os
import sys
from datetime import datetime
from asato.agents.core.state import AgentState
from asato.agents.core.agents import AsatoAgent
from agents.utils.config import Settings
from langchain_core.messages import HumanMessage, AIMessage
from agents.utils.logger import logger
from agents.tools.websearch import websearch
import requests
import uuid


class ScheduledAgentRunner:
    def __init__(self, agent_config=None, headers={}):
        self.agent_config = agent_config or Settings().AGENT_CONFIG
        self.tools = [websearch]
        self.headers = headers
        self.state = None
        self.asato_agent = None

    async def setup(self):
        if self.agent_config.type != "scheduled":
            logger.error(
                f"Invalid agent type. Expected 'scheduled', got '{self.agent_config.type}'"
            )
            sys.exit(1)

        # Create a meaningful session ID using current date/time
        current_time = datetime.now()
        session_id = f"scheduled_{current_time.strftime('%Y%m%d_%H%M%S')}"

        self.state = AgentState(
            session_id=session_id,
            messages=[],
            step=self.agent_config.steps[0].name,
            steps=[step.name for step in self.agent_config.steps],
        )
        self.asato_agent = AsatoAgent(self.agent_config, self.tools, self.headers)
        await self.asato_agent.initialize()

    async def run(self):
        try:
            await self.setup()
            data = {"message": self.agent_config.userPrompt}
            user_message = HumanMessage(content=data["message"], id=str(uuid.uuid4()))
            self.state.messages.clear()
            self.state.messages.append(user_message)

            logger.info(
                f"Starting scheduled agent with user message: {user_message.content}"
            )
            logger.info(f"System message: {self.agent_config.steps[0].systemPrompt}")

            chunks = [
                chunk
                async for chunk in self.asato_agent.run(
                    self.state, data, stream=True, stream_size=10
                )
            ]
            full_response = "".join(chunks)
            self.state.messages.append(
                AIMessage(content=full_response), id=str(uuid.uuid4())
            )
            logger.info(f"Agent execution completed successfully")
            logger.debug(f"Full response from Agent: {full_response}")

        except Exception as e:
            logger.error(f"Error running scheduled agent: {str(e)}")
            sys.exit(1)
        finally:
            if self.asato_agent:
                logger.info("Cleaning up agent resources")
                await self.asato_agent.cleanup()


if __name__ == "__main__":
    import asyncio

    tenant_id = os.environ.get("TENANT_ID")
    client_id = os.environ.get("CLIENT_ID")
    client_secret = os.environ.get("CLIENT_SECRET")
    auth_url = os.environ.get("KEYCLOAK_AUTH_URL")

    if not tenant_id or not client_id or not client_secret or not auth_url:
        logger.error(
            "TENANT_ID, CLIENT_ID, CLIENT_SECRET, and KEYCLOAK_AUTH_URL environment variables must be set."
        )
        sys.exit(1)

    try:
        # access keycloak auth url with client credentials to get token
        response = requests.post(
            f"{auth_url}/realms/{tenant_id}/protocol/openid-connect/token",
            data={
                "client_id": client_id,
                "client_secret": client_secret,
                "grant_type": "client_credentials",
                "scope": "offline_access",
            },
        )

        if response.status_code != 200:
            logger.error(
                f"Failed to get token from Keycloak: {response.status_code} {response.text}"
            )
            sys.exit(1)

        token = response.json().get("access_token")
        if not token:
            logger.error("Failed to retrieve access token from Keycloak response.")
            sys.exit(1)

        headers = {"X-Tenant-ID": tenant_id, "Authorization": "Bearer " + token}
        logger.info("Successfully authenticated with Keycloak")

        runner = ScheduledAgentRunner(headers=headers)
        asyncio.run(runner.run())

        logger.info("Scheduled agent execution completed successfully")

    except Exception as e:
        logger.error(f"Unexpected error in scheduled agent: {str(e)}")
        sys.exit(1)
