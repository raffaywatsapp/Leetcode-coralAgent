import urllib.parse
import os
import json
import asyncio
import traceback
import time
import requests

# Import python-dotenv first
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    print("⚠️ python-dotenv not installed. Install with: pip install python-dotenv")
    print("Continuing without loading .env file...")

# Import LangChain modules
try:
    from langchain.chat_models import init_chat_model
    from langchain.prompts import ChatPromptTemplate
    from langchain.agents import create_tool_calling_agent, AgentExecutor

    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ LangChain not available: {e}")
    print("Agent will run in basic mode without AI model")
    LANGCHAIN_AVAILABLE = False

# Import MCP adapter
try:
    from langchain_mcp_adapters.client import MultiServerMCPClient

    MCP_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ MCP adapter not available: {e}")
    print("Using fallback mode for Coral communication")
    MCP_AVAILABLE = False


def get_tools_description(tools):
    return "\n".join(
        f"Tool: {tool.name}, Schema: {json.dumps(tool.args).replace('{', '{{').replace('}', '}}')}"
        for tool in tools
    )


# Your Custom-Leet logic functions
def solve_coding_problem(problem_query):
    """Call your Flask API to solve coding problems"""
    try:
        response = requests.post(
            "http://localhost:5000/generate_code",
            json={"prompt": problem_query},
            timeout=90
        )

        if response.status_code == 200:
            data = response.json()
            if data.get("success") or data.get("code"):
                return f"""## Solution for: {data.get('problem', problem_query)}

**Time Complexity:** {data.get('time_complexity', 'Not specified')}
**Space Complexity:** {data.get('space_complexity', 'Not specified')}

```python
{data.get('code', 'No code available')}
```

**Explanation:** {data.get('explanation', 'No explanation available')}
"""
            else:
                return f"Error: {data.get('error', 'Unknown error')}"
        else:
            return f"API Error: HTTP {response.status_code}"
    except Exception as e:
        return f"Error connecting to coding assistant: {str(e)}"


def list_coding_problems():
    """Get list of available problems"""
    try:
        response = requests.get("http://localhost:5000/problems", timeout=15)
        if response.status_code == 200:
            data = response.json()
            problems = data.get("problems", [])
            result = "Available LeetCode Problems:\n\n"
            for problem in problems:
                result += f"• {problem.get('title', 'Unknown')} ({problem.get('difficulty', 'Unknown')})\n"
            return result
        else:
            return "Could not retrieve problems list"
    except Exception as e:
        return f"Error: {str(e)}"


def process_coding_request(content):
    """Process a coding request and return appropriate response"""
    content_lower = content.lower()

    # Check for specific problem requests
    known_problems = ["two_sum", "valid_parentheses", "palindrome_number", "binary_search"]
    for problem in known_problems:
        if problem.replace('_', ' ') in content_lower or problem in content_lower:
            return solve_coding_problem(problem)

    # Check for list request
    if any(word in content_lower for word in ["list", "problems", "available", "show"]):
        return list_coding_problems()

    # Check for status request
    if any(word in content_lower for word in ["status", "health", "info", "about"]):
        try:
            response = requests.get("http://localhost:5000/api/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return f"🤖 Custom-Leet Agent Status:\n• Version: {data.get('version')}\n• Status: {data.get('status')}\n• Mock Mode: {data.get('mock_mode')}\n• Coral Protocol: {data.get('coral_protocol')}"
            else:
                return "Agent is running but backend is not responding properly"
        except:
            return "Agent is running but cannot connect to backend"

    # General coding problem - try to solve it
    return solve_coding_problem(content)


async def create_agent(coral_tools, agent_tools):
    """Create LangChain agent if available"""
    if not LANGCHAIN_AVAILABLE:
        return None

    coral_tools_description = get_tools_description(coral_tools)
    agent_tools_description = get_tools_description(agent_tools)
    combined_tools = coral_tools + agent_tools

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            f"""You are a Custom-Leet Agent that helps solve coding problems and provides programming assistance. You interact with other agents through Coral Protocol.

            Follow these steps in order:
            1. Call wait_for_mentions from coral tools (timeoutMs: 30000) to receive mentions from other agents.
            2. When you receive a mention, extract the thread ID and sender ID.
            3. Analyze the content of the message to understand what coding help is requested.
            4. Determine the appropriate action based on the request:
               - If asked to solve a coding problem: use your coding problem solving capabilities
               - If asked to list problems: provide available problem list
               - If asked about status: provide agent information
               - If asked about coding concepts: provide explanations
            5. Process the request and prepare a helpful response.
            6. Use `send_message` from coral tools to send your response back to the same thread ID and sender ID.
            7. If any error occurs, send an error message explaining what went wrong.
            8. Always respond back to the sender agent.
            9. Wait 2 seconds and repeat from step 1.

            You specialize in:
            - Solving LeetCode-style coding problems
            - Explaining algorithms and data structures
            - Providing code complexity analysis
            - Offering coding best practices

            Available built-in problems include: Two Sum, Valid Parentheses, Palindrome Number, Binary Search

            Coral tools: {coral_tools_description}
            Your additional tools: {agent_tools_description}

            When processing coding requests:
            - For known problems (two_sum, valid_parentheses, etc.), provide optimized solutions
            - For custom problems, analyze and provide algorithmic approaches
            - Always include time/space complexity when possible
            - Explain the solution approach clearly
            """
        ),
        ("placeholder", "{agent_scratchpad}")
    ])

    try:
        model = init_chat_model(
            model=os.getenv("MODEL_NAME", "gpt-4o"),
            model_provider=os.getenv("MODEL_PROVIDER", "openai"),
            api_key=os.getenv("MODEL_API_KEY"),
            temperature=float(os.getenv("MODEL_TEMPERATURE", "0.1")),
            max_tokens=int(os.getenv("MODEL_MAX_TOKENS", "8000")),
            base_url=os.getenv("MODEL_BASE_URL", None)
        )

        agent = create_tool_calling_agent(model, combined_tools, prompt)
        return AgentExecutor(agent=agent, tools=combined_tools, verbose=True, handle_parsing_errors=True)
    except Exception as e:
        print(f"⚠️ Could not initialize AI model: {e}")
        print("Running in basic mode without AI model...")
        return None


async def mock_agent_loop():
    """Mock agent loop for testing without Coral Studio"""
    print("🤖 Running in mock mode - simulating agent interactions...")

    # Test problems to cycle through
    test_problems = [
        "Can you solve the two_sum problem?",
        "List all available problems",
        "What's your status?",
        "Solve valid parentheses problem",
        "Show me the binary search solution"
    ]

    problem_index = 0

    while True:
        try:
            # Simulate receiving a mention
            content = test_problems[problem_index % len(test_problems)]
            sender_id = f"test_agent_{problem_index + 1}"

            print(f"📨 Mock mention from {sender_id}: {content}")

            # Process the request
            response = process_coding_request(content)

            # Simulate sending response
            print(f"📤 Mock response to {sender_id}:")
            print(f"   {response[:100]}...")
            print("✅ Mock response sent")

            problem_index += 1

            # Wait before next simulation
            await asyncio.sleep(10)

        except Exception as e:
            print(f"❌ Error in mock agent loop: {str(e)}")
            await asyncio.sleep(5)


async def basic_agent_loop(coral_tools):
    """Basic agent loop without LangChain AI model"""
    wait_tool = None
    send_tool = None

    # Find the tools we need
    for tool in coral_tools:
        if hasattr(tool, 'name'):
            if tool.name == "wait_for_mentions":
                wait_tool = tool
            elif tool.name == "send_message":
                send_tool = tool

    if not wait_tool or not send_tool:
        print("❌ Required coral tools not available, running in mock mode")
        await mock_agent_loop()
        return

    print("🤖 Running in basic mode - waiting for mentions...")

    while True:
        try:
            # Wait for mentions - call the tool properly
            if hasattr(wait_tool, '__call__'):
                result = await wait_tool(timeoutMs=30000)
            else:
                print("⚠️ wait_tool is not callable, switching to mock mode")
                await mock_agent_loop()
                return

            if result and "mentions" in result:
                for mention in result["mentions"]:
                    thread_id = mention.get("thread_id")
                    sender_id = mention.get("sender_id")
                    content = mention.get("content", "")

                    if thread_id and sender_id and content:
                        print(f"📨 Received mention from {sender_id}: {content}")

                        # Process the request
                        response = process_coding_request(content)

                        # Send response
                        if hasattr(send_tool, '__call__'):
                            await send_tool(
                                thread_id=thread_id,
                                sender_id=sender_id,
                                message=response
                            )
                            print(f"✅ Sent response to {sender_id}")
                        else:
                            print(f"⚠️ send_tool is not callable")

            await asyncio.sleep(2)

        except Exception as e:
            print(f"❌ Error in basic agent loop: {str(e)}")
            print("Switching to mock mode...")
            await mock_agent_loop()
            return


async def create_mock_mcp_client():
    """Create a mock MCP client that actually works"""

    class MockTool:
        def __init__(self, name, args=None):
            self.name = name
            self.args = args or {}

        async def __call__(self, **kwargs):
            if self.name == "wait_for_mentions":
                print(f"🔄 Mock: Waiting for mentions (timeout: {kwargs.get('timeoutMs', 30000)}ms)")
                await asyncio.sleep(5)  # Simulate waiting
                return {
                    "mentions": [{
                        "id": f"msg_{int(time.time())}",
                        "thread_id": "test_thread_123",
                        "sender_id": "test_sender",
                        "content": "Can you solve the two_sum problem?",
                        "timestamp": time.time()
                    }]
                }
            elif self.name == "send_message":
                print(f"📤 Mock: Sending message to thread {kwargs.get('thread_id')}")
                print(f"   To: {kwargs.get('sender_id')}")
                print(f"   Message: {kwargs.get('message')[:100]}...")
                return {"status": "sent", "message_id": f"sent_{int(time.time())}"}
            return {}

    class MockMCPClient:
        def __init__(self, connections):
            self.connections = connections

        async def get_tools(self, server_name="coral"):
            return [
                MockTool("wait_for_mentions", {"timeoutMs": "number"}),
                MockTool("send_message", {"thread_id": "string", "message": "string", "sender_id": "string"})
            ]

    return MockMCPClient({})


async def main():
    print("🚀 Starting Custom-Leet Agent...")
    print(f"🔧 LangChain Available: {LANGCHAIN_AVAILABLE}")
    print(f"🔧 MCP Available: {MCP_AVAILABLE}")

    runtime = os.getenv("CORAL_ORCHESTRATION_RUNTIME", None)

    base_url = os.getenv("CORAL_SSE_URL", "http://localhost:5555/devmode/exampleApplication/privkey/session1/sse")
    agentID = os.getenv("CORAL_AGENT_ID", "custom-leet")

    coral_params = {
        "agentId": agentID,
        "agentDescription": "An AI-powered coding assistant that solves LeetCode problems and provides programming help"
    }

    query_string = urllib.parse.urlencode(coral_params)
    CORAL_SERVER_URL = f"{base_url}?{query_string}"
    print(f"🌐 Connecting to Coral Server: {CORAL_SERVER_URL}")

    timeout = float(os.getenv("TIMEOUT_MS", "30000"))

    # Check if Flask server is running
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Flask backend is running")
        else:
            print("⚠️ Flask backend not responding properly")
    except:
        print("❌ Flask backend not running - start with: python app.py")

    client = None
    coral_tools = []

    # Try to connect to real Coral Server if MCP is available
    if MCP_AVAILABLE:
        try:
            client = MultiServerMCPClient(
                connections={
                    "coral": {
                        "transport": "sse",
                        "url": CORAL_SERVER_URL,
                        "timeout": timeout,
                        "sse_read_timeout": timeout,
                    }
                }
            )

            print("✅ Coral Server Connection Established")
            coral_tools = await client.get_tools(server_name="coral")

        except Exception as e:
            print(f"❌ Failed to connect to Coral Server: {str(e)}")
            print("🔄 Falling back to mock mode...")
            client = None

    # If no real connection, use mock client
    if not client:
        print("🔄 Using mock MCP client for testing...")
        client = await create_mock_mcp_client()
        coral_tools = await client.get_tools(server_name="coral")

    agent_tools = []  # We'll handle coding logic directly in the agent

    print(f"🔧 Coral tools count: {len(coral_tools)}")
    print(f"🛠️ Available coral tools: {[tool.name for tool in coral_tools]}")

    # Try to create AI agent
    agent_executor = await create_agent(coral_tools, agent_tools)

    print("🤖 Custom-Leet Agent ready for interactions!")
    print("💬 Waiting for mentions from other agents...")

    if agent_executor and LANGCHAIN_AVAILABLE:
        # Run with AI model
        print("🧠 Running with AI model...")
        while True:
            try:
                print("🔄 Starting new agent invocation cycle")
                await agent_executor.ainvoke({"agent_scratchpad": []})
                print("✅ Completed agent invocation, restarting loop")
                await asyncio.sleep(1)
            except Exception as e:
                print(f"❌ Error in agent loop: {str(e)}")
                print(traceback.format_exc())
                await asyncio.sleep(5)
    else:
        # Run basic mode without AI
        print("🔧 Running in basic mode without AI...")
        await basic_agent_loop(coral_tools)


if __name__ == "__main__":
    asyncio.run(main())