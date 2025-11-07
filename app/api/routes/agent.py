
import asyncio
import json
from queue import Queue
from typing import Generator, Any

from anyio import to_thread
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from app.ai.orchestrator import run_ai_agent
from app.ai.session_state import session
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


class AgentRequest(BaseModel):
    user_input: str
    trip_id: str | None = None
    event_id: str | None = None


@router.post("/agent/stream")
async def stream_agent_response(
    request: AgentRequest,
    user: User = Depends(get_current_user)
):
    """
    Streams responses from the AI agent using Server-Sent Events (SSE).

    Accepts the user's query and optional context (trip_id, event_id).
    """
    update_queue = Queue()  # A standard thread-safe queue

    # Set user_id in session for the AI agent to use
    session.user_id = user.id

    async def agent_task():
        # Run the synchronous AI agent function in a separate thread
        await to_thread.run_sync(
            run_ai_agent,
            request.user_input,
            update_queue,
            request.trip_id,
            request.event_id
        )
        # Signal the end of the stream
        update_queue.put(None)

    async def event_generator() -> Generator[str, Any, None]:
        # Start the agent task in the background
        task = asyncio.create_task(agent_task())

        while True:
            # Get a message from the queue, running the blocking `get` in a thread
            message = await to_thread.run_sync(update_queue.get)
            if message is None:
                # End of stream signal received
                break

            # SSE format: "data: <json_string>\n\n"
            yield f"data: {json.dumps(message)}\n\n"

        await task  # Ensure the background agent task is complete

    return StreamingResponse(event_generator(), media_type="text/event-stream")
