"""The agent: LLM client, prompts, planners, reflection and the control loop.

Owned by the agent-core role. Never imports tools/ or models/; the runner
passes in the data profile and the algorithm catalog as plain data.
"""
