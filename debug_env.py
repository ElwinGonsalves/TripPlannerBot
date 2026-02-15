import sys
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")

try:
    import langchain
    print(f"LangChain version: {langchain.__version__}")
except ImportError:
    print("LangChain not found")

try:
    from langchain.agents import AgentExecutor
    print("Successfully imported AgentExecutor from langchain.agents")
except ImportError as e:
    print(f"Failed to import AgentExecutor: {e}")
    # Try finding where it is
    import langchain.agents
    print(f"langchain.agents contents: {dir(langchain.agents)}")

try:
    import torch
    print(f"Torch version: {torch.__version__}")
except ImportError:
    print("Torch not found")
