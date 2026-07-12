import requests
from langchain_core.tools import tool

API_BASE = "http://localhost:9090"
_current_token = ""


def set_token(token: str):
    global _current_token
    _current_token = token


def _call_java(path, params):
    headers = {"token": _current_token, "Content-Type": "application/json"}
    resp = requests.post(f"{API_BASE}{path}", json=params, headers=headers, timeout=10)
    data = resp.json()

    # 兼容两种返回格式
    if data.get("respStatus"):
        return str(data.get("respData", ""))
    if "list" in data:
        return str(data.get("list", []))
    return f"查询失败: {data.get('respMessage', data.get('resultHint', '未知错误'))}"


@tool
def query_project(project_name: str = "") -> str:
    """查询项目信息，可按项目名称关键词筛选"""
    return _call_java("/queryPrpMarketProjectList", {"projectName": project_name})


@tool
def query_project_sub(id: str = "") -> str:
    """查询项目明细物资，需要按项目ID进行查询"""
    return _call_java("/queryPrpMarketProjectSub3List", {"mid": id})


@tool
def query_sale_contract(contract_name: str = "") -> str:
    """查询正式销售合同信息，可按合同名称关键词筛选"""
    return _call_java("/queryPrpContratFormalsaleList", {"contractName": contract_name})


@tool
def query_purchase_contract(contract_name: str = "") -> str:
    """查询采购合同信息，可按合同名称关键词筛选"""
    return _call_java("/queryPrpContratProreviewList", {"contractName": contract_name})


TOOLS = [query_project, query_project_sub, query_sale_contract, query_purchase_contract]
