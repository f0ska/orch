"""Local stand-in for both model APIs: records each request and makes Root start one agent."""
import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AGENT_PROMPT = "Answer: done."


@contextmanager
def stub_model(agent):
    """Yields the server's base URL and the list that receives each request body."""
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["content-length"])))
            requests.append(body)
            events = claude_events(body, agent) if "messages" in body else codex_events(body, agent)
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.end_headers()
            for event in events:
                self.wfile.write(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n".encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", requests
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def claude_events(body, agent):
    # The prompt is in the messages of the agent and, once it has started the agent, of Root.
    started = AGENT_PROMPT in json.dumps(body["messages"])
    if any(tool.get("name") == "Agent" for tool in body.get("tools", [])) and not started:
        stop, block = "tool_use", {"type": "tool_use", "id": "toolu_1", "name": "Agent", "input": {}}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(
            {"description": "check", "prompt": AGENT_PROMPT, "subagent_type": agent})}
    else:
        stop, block = "end_turn", {"type": "text", "text": ""}
        delta = {"type": "text_delta", "text": "done"}
    message = {"id": "msg_1", "type": "message", "role": "assistant", "model": body["model"], "content": [],
               "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
    return [
        {"type": "message_start", "message": message},
        {"type": "content_block_start", "index": 0, "content_block": block},
        {"type": "content_block_delta", "index": 0, "delta": delta},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 1}},
        {"type": "message_stop"},
    ]


def codex_events(body, agent):
    types = [item.get("type") for item in body["input"]]
    calls = types.count("function_call_output")
    if "agent_message" in types or calls > 1:  # the agent itself, or Root after the agent has answered
        item = {"type": "message", "role": "assistant", "id": "msg_1", "content": [{"type": "output_text", "text": "done"}]}
    elif calls == 0:
        item = codex_call("spawn_agent", {
            "task_name": "check", "message": AGENT_PROMPT, "agent_type": agent, "fork_turns": "none"})
    else:  # codex exec can exit before the first request of an agent nobody waits for
        item = codex_call("wait_agent", {"timeout_ms": 30000})
    usage = {"input_tokens": 1, "input_tokens_details": None, "output_tokens": 1, "output_tokens_details": None,
             "total_tokens": 2}
    return [
        {"type": "response.created", "response": {"id": "resp_1"}},
        {"type": "response.output_item.done", "item": item},
        {"type": "response.completed", "response": {"id": "resp_1", "usage": usage}},
    ]


def codex_call(name, arguments):
    return {"type": "function_call", "call_id": f"call_{name}", "namespace": "collaboration", "name": name,
            "arguments": json.dumps(arguments)}
