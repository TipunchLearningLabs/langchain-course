from langchain.agents import create_agent
from langgraph.graph.state import CompiledStateGraph

agent = create_agent(model="anthropic:claude-sonnet-5-6", tools=[])

print(isinstance(agent, CompiledStateGraph))  # True
print(agent.get_graph().draw_mermaid())       # la structure du graphe