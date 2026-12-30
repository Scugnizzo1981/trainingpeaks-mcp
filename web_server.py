import os
import uvicorn
import tp_mcp.server as tp_mod

app_obj = getattr(tp_mod, "mcp", None) or getattr(tp_mod, "server", None)

# In mcp 2.x, MCPServer espone streamable_http_app() per il trasporto HTTP moderno
if hasattr(app_obj, "streamable_http_app"):
    app = app_obj.streamable_http_app(host="0.0.0.0")
else:
    from mcp.server.sse import SseServerTransport
    from starlette.applications import Starlette
    from starlette.routing import Mount, Route

    sse = SseServerTransport("/messages/")

    async def handle_sse(request):
        async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
            await app_obj.run(streams[0], streams[1], app_obj.create_initialization_options())

    app = Starlette(
        routes=[
            Route("/sse", endpoint=handle_sse),
            Mount("/messages/", app=sse.handle_post_message),
        ]
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
