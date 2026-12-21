FROM python:3.12-slim

LABEL io.modelcontextprotocol.server.name="io.github.hu-zlatan/embodied-ai-radar"
LABEL org.opencontainers.image.source="https://github.com/hu-zlatan/embodied-ai-radar"
LABEL org.opencontainers.image.description="Zero-dependency stdio MCP server for Embodied AI Radar (embodied-ai-radar.com)"
LABEL org.opencontainers.image.licenses="MIT"

WORKDIR /app
COPY scripts/radar_mcp.py /app/scripts/radar_mcp.py

ENV PYTHONUNBUFFERED=1 \
    RADAR_CACHE_DIR=/tmp/embodied-ai-radar-cache

ENTRYPOINT ["python3", "/app/scripts/radar_mcp.py"]
