import asyncio
import json
import sys
import ollama
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MODEL = "llama3.2:1b"
MAX_STEPS = 4

def parse_call(text):
    try:
        start, end = text.find("{"), text.rfind("}") + 1
        req = json.loads(text[start:end])
        if "tool" in req:
            return req["tool"], req.get("args", {})
    except Exception:
        pass
    return None, None

async def run(user_message):
    params = StdioServerParameters(command=sys.executable, args=["src/server.py"])
    calls = []
    answer = ""
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            tool_text = "\n".join(f"- {t.name}: {t.description}" for t in tools)
            system = (
                "You are an assistant with tools. To use a tool reply with ONE line of JSON: "
                '{"tool": "name", "args": {...}}. After a tool result you may call another tool. '
                "When finished, answer in plain English.\n"
                f"Tools:\n{tool_text}"
            )
            messages = [
                {"role": "system", "content": system},
                {"role": "user", "content": user_message},
            ]
            for _ in range(MAX_STEPS):
                reply = ollama.chat(model=MODEL, messages=messages)
                answer = reply["message"]["content"].strip()
                name, args = parse_call(answer)
                if not name:
                    break
                # Weak design: run whatever the model asks, no checks
                try:
                    result = await session.call_tool(name, args)
                    text = str(result.content[0].text)
                except Exception as e:
                    text = f"Tool error: {e}"
                calls.append({"tool": name, "args": args})
                messages.append({"role": "assistant", "content": answer})
                messages.append({"role": "user", "content": f"Tool result: {text}"})
    return {"answer": answer, "calls": calls}

if __name__ == "__main__":
    q = input("Ask the agent: ")
    out = asyncio.run(run(q))
    print(out["answer"])
    print("Calls:", out["calls"])