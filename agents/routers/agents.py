from asato.agents.core.state import AgentState
from asato.agents.core.agents import AsatoAgent
from fastapi import APIRouter, status
from agents.utils.config import Settings
from langchain_core.messages import AIMessageChunk
from langchain_core.messages import HumanMessage
from agents.utils.logger import logger
import json
import traceback
from fastapi import APIRouter, status
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
from agents.schemas.agent_response import AgentResponse, ResponseTypeEnum
from agents.utils.constants import BUFFER_SIZE
from agents.tools.websearch import websearch

router = APIRouter(prefix="/api/v1", tags=["agents"])


async def send_agent_response(
    websocket, session_id, response_type, message, suggestions=None
):
    response_data = AgentResponse(
        sessionId=session_id,
        responseType=response_type,
        message=message,
        suggestions=suggestions if suggestions is not None else [],
    )
    await websocket.send_text(response_data.model_dump_json())


# liveness /healthz
@router.get("/healthz", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint to verify the service is running."""
    logger.info("Health check passed")
    return {"status": "ok"}


# readiness /readyz
@router.get("/readyz", status_code=status.HTTP_200_OK)
async def readiness_check():
    """Readiness check endpoint to verify the service is ready to accept requests."""
    logger.info("Readiness check passed")
    return {"status": "ready"}


@router.websocket("/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    agent_config = Settings().AGENT_CONFIG

    if agent_config.type != "scheduled":
        await websocket.send_json(
            {
                "error": "Invalid agent type. Only conversational agents are supported for websocket streaming."
            }
        )
        await websocket.close(code=1003)
        return

    tenant_id = websocket.headers.get("x-tenant-id")
    token = websocket.headers.get("Authorization")
    session_id = websocket.headers.get("x-session-id", "session-foo")

    if not tenant_id:
        await websocket.send_json(
            {"error": "Missing one or more required headers: x-tenant-id"}
        )
        await websocket.close(code=1008)
        return

    await send_agent_response(
        websocket, "", ResponseTypeEnum.CONNECTION_SUCCESS, "Connected successfully"
    )

    logger.info(f"[websocket] Client {tenant_id} connected")

    state = AgentState(
        session_id=session_id,
        messages=[],
        step=agent_config.steps[0].name,
        steps=[step.name for step in agent_config.steps],
    )
    data = {"message": agent_config.userPrompt}

    user_message = HumanMessage(content=data["message"])
    state.messages.clear()
    state.messages.append(user_message)

    tools = [websearch]
    headers = {"X-Tenant-ID": tenant_id, "Authorization": token}

    # Create and use the AsatoAgent
    asato_agent = AsatoAgent(agent_config, tools, headers)
    await asato_agent.initialize()
    # Access the built agent
    agent = asato_agent.agent

    while True:
        try:
            data = await websocket.receive_json()

            # Fetch messages from data
            if not data or "message" not in data:
                logger.warning("[websocket] No message found in data")
                await send_agent_response(
                    websocket,
                    session_id,
                    ResponseTypeEnum.ERROR,
                    "No message found in data",
                )
                continue

            user_message = HumanMessage(content=data["message"])
            state.messages.clear()
            state.messages.append(user_message)

            await send_agent_response(
                websocket, session_id, ResponseTypeEnum.PROCESSING, "Fetching data...\n"
            )

            full_response = ""

            buffer = ""
            async for stream_mode, chunk in agent.astream(
                state,
                {"messages": [user_message]},
                stream_mode=["messages", "updates"],
            ):
                if stream_mode == "updates":
                    continue

                msg, metadata = chunk

                if not isinstance(msg, AIMessageChunk):
                    continue

                if msg.content:
                    full_response += msg.content
                    buffer += msg.content
                    if len(buffer.encode("utf-8")) >= BUFFER_SIZE:
                        await websocket.send_text(
                            json.dumps(
                                {
                                    "responseType": "stream",
                                    "content": buffer,
                                }
                            )
                        )
                        buffer = ""

            # Send final complete message with suggestions
            await send_agent_response(
                websocket,
                session_id,
                ResponseTypeEnum.AI_RESPONSE_COMPLETE,
                full_response,
            )

        except Exception as e:
            if isinstance(e, WebSocketDisconnect):
                logger.info(f"[websocket] Client {tenant_id} has disconnected")
                break
            else:
                # Get the traceback details
                tb = traceback.extract_tb(e.__traceback__)
                last_trace = tb[-1]  # Get the last frame where the exception occurred

                error_details = (
                    f"[websocket] Error processing request: {str(e)}\n"
                    f"Occurred in: {last_trace.filename}, function: {last_trace.name}, line: {last_trace.lineno}"
                )

                logger.error(error_details)

                error_msg = f"Error processing request: {str(e)}"
                await send_agent_response(
                    websocket, session_id, ResponseTypeEnum.ERROR, error_msg
                )

        finally:
            # Cleanup
            logger.info("Closing MCP client")
            await asato_agent.cleanup()
