from typing import AsyncGenerator
from starlette.responses import StreamingResponse
def sse_response(gen: AsyncGenerator[str, None]):
    headers = {"Cache-Control": "no-cache", "Connection": "keep-alive"}
    return StreamingResponse(gen, media_type="text/event-stream", headers=headers)
def format_sse(data: str) -> str:
    return f"data: {data}\n\n"
