"""
Agent assembly - builds the LLM, tools, memory-aware prompt, and a per-session AgentExecutor.

Note: in the notebook version, memory was a single global object because there was only
one user. A real web app can have many simultaneous users, so each session gets its own
AgentExecutor + memory, keyed by a session_id the frontend generates per browser tab.
"""

from typing import Dict

from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_react_agent
from langchain.memory import ConversationBufferMemory
from langchain_core.prompts import PromptTemplate

from rag import build_retriever
from tools import make_policy_tool, fee_calculator

llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
retriever = build_retriever()  # built once at startup, reused by every session

university_policy_qa = make_policy_tool(llm, retriever)
TOOLS = [university_policy_qa, fee_calculator]

CHAT_REACT_PROMPT = PromptTemplate.from_template("""Assistant is a helpful university assistant for UET Lahore. It can answer questions about university policies using a search tool, and calculate student fees using a calculator tool.

TOOLS:
------
Assistant has access to the following tools:

{tools}

To use a tool, use the following format:

Thought: Do I need to use a tool? Yes
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action

When you have a response to say to the Human, or if you do not need to use a tool, you MUST use the format:

Thought: Do I need to use a tool? No
Final Answer: [your response here]

IMPORTANT: For any question about university policies, rules, regulations, admissions, or fees, you MUST use one of the tools above to find the answer - even if it feels similar to something discussed earlier. Never answer a policy or fee question from memory, general knowledge, or the conversation history alone.

Begin!

Previous conversation history:
{chat_history}

New input: {input}
{agent_scratchpad}""")

_session_executors: Dict[str, AgentExecutor] = {}


def get_agent_executor(session_id: str) -> AgentExecutor:
    """Returns this session's AgentExecutor, creating it (with fresh memory) on first use."""
    if session_id not in _session_executors:
        memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
        agent = create_react_agent(llm=llm, tools=TOOLS, prompt=CHAT_REACT_PROMPT)
        _session_executors[session_id] = AgentExecutor(
            agent=agent,
            tools=TOOLS,
            memory=memory,
            verbose=True,
            max_iterations=6,
            handle_parsing_errors=True,
        )
    return _session_executors[session_id]
