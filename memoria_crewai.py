"""Memoria long-term memory tools for CrewAI.

CrewAI agents forget everything between runs. These tools give a crew a
signed, verifiable long-term memory through Memoria's MCP endpoint.

Usage:
    export MEMORIA_API_KEY=mem_your_own_key
    from memoria_crewai import memoria_tools
    agent = Agent(role="...", goal="...", backstory="...", tools=memoria_tools())

The endpoint already ends in /mcp. Do not append /mcp again.
"""
import json
import os
import urllib.request

ENDPOINT = "https://www.memoriaagent.site/mcp"


class MemoriaClient:
    """Minimal MCP client: initialize, initialized, then tools/call."""

    def __init__(self, api_key=None):
        self.key = (api_key or os.environ.get("MEMORIA_API_KEY") or "").strip()
        if not self.key:
            raise RuntimeError("set MEMORIA_API_KEY first")
        self.session_id = None
        self._handshake()

    def _post(self, payload):
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": "Bearer " + self.key,
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        req = urllib.request.Request(
            ENDPOINT, data=json.dumps(payload).encode(), headers=headers
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            self.session_id = resp.headers.get("Mcp-Session-Id") or self.session_id
            return resp.read().decode()

    def _handshake(self):
        raw = self._post({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26", "capabilities": {},
                "clientInfo": {"name": "memoria-crewai-starter", "version": "1.0"},
            },
        })
        self._parse(raw)  # raise a clear error if initialize failed
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def call(self, tool, arguments):
        raw = self._post({
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        })
        data = self._parse(raw)
        result = data.get("result") or {}
        content = result.get("content") or []
        text = next((c.get("text") for c in content
                     if isinstance(c, dict) and c.get("text")), None)
        if text is None:
            raise RuntimeError("Memoria returned no text result: "
                               + json.dumps(data)[:300])
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            parsed = {"text": text}
        if result.get("isError"):
            raise RuntimeError("Memoria tool error: " + text[:300])
        return parsed

    @staticmethod
    def _parse(raw):
        """Parse a JSON or SSE (data: lines) JSON-RPC response."""
        candidates = []
        event = []
        for line in raw.splitlines() + [""]:
            if line.startswith("data:"):
                event.append(line[5:].lstrip())
            elif not line.strip() and event:
                candidates.append("\n".join(event))
                event = []
        if not candidates:
            candidates = [raw]
        data = None
        for candidate in candidates:
            try:
                parsed = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, dict) and ("result" in parsed
                                             or "error" in parsed):
                data = parsed
        if data is None:
            raise RuntimeError("unreadable Memoria response: " + raw[:300])
        if "error" in data:
            raise RuntimeError("Memoria error: "
                               + json.dumps(data["error"])[:300])
        return data

    def save(self, note, reason, topic):
        return self.call("save_memory",
                         {"note": note, "reason": reason, "topic": topic})

    def find(self, query, limit=5):
        return self.call("find_memory", {"query": query, "limit": limit})


def memoria_tools(api_key=None):
    """Return CrewAI tools: save to Memoria and recall from Memoria."""
    from crewai.tools import BaseTool
    from pydantic import BaseModel, Field

    client = MemoriaClient(api_key)

    class SaveInput(BaseModel):
        note: str = Field(description="The fact to remember")
        reason: str = Field(description="Why it matters")
        topic: str = Field(description="Short topic path, e.g. ops/deploy")

    class MemoriaSaveTool(BaseTool):
        name: str = "memoria_save"
        description: str = (
            "Save a fact to long-term Memoria memory so future crew runs "
            "can recall it. Returns a signed receipt."
        )
        args_schema: type[BaseModel] = SaveInput

        def _run(self, note: str, reason: str, topic: str) -> str:
            result = client.save(note, reason, topic)
            return json.dumps({
                "memory_id": result.get("memory_id"),
                "verification": result.get("verification"),
                "receipt_status": (result.get("receipt") or {}).get("status"),
            })

    class FindInput(BaseModel):
        query: str = Field(description="What to recall")

    class MemoriaFindTool(BaseTool):
        name: str = "memoria_find"
        description: str = (
            "Recall facts saved in long-term Memoria memory by earlier "
            "crew runs. Results carry a verification status."
        )
        args_schema: type[BaseModel] = FindInput

        def _run(self, query: str) -> str:
            return json.dumps(client.find(query))[:4000]

    return [MemoriaSaveTool(), MemoriaFindTool()]
