import configparser
import json

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.redis import RedisSaver
from agent.tools import TOOLS, set_token


config_parser = configparser.ConfigParser()
config_parser.read("config.ini")
api_key = config_parser.get("model", "DASHSCOPE_API_KEY")
base_url = config_parser.get("model", "BASE_URL")

model = ChatOpenAI(model="qwen3.7-plus", base_url=base_url, api_key=api_key)

SYSTEM_PROMPT = """你是一个智能采购助手，帮助项目经理查询供应链信息。
你有以下工具可用：
- query_project: 查询项目立项信息
- query_project_sub: 查询项目明细物资
- query_sale_contract: 查询正式销售合同信息
- query_purchase_contract: 查询采购合同信息

请根据用户的问题选择合适的工具来查询，并用表格形式返回结果。"""
checkpointer = RedisSaver("redis://localhost:6379")
checkpointer.setup()
agent = create_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=TOOLS,
    checkpointer=checkpointer,
)


def stream(user_message, token, session_id):
    set_token(token)
    config = {"configurable": {"thread_id": session_id}}
    for msg_chunk, _ in agent.stream(
            {"messages": [{"role": "user", "content": user_message}]},
            stream_mode="messages",
            config=config,
    ):
        if msg_chunk.type == "tool":
            continue
        if msg_chunk.content:
            yield f"data: {json.dumps({'content': msg_chunk.content})}\n\n"
    yield "data: [DONE]\n\n"
