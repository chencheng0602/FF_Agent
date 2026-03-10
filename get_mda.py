"""年报管理层讨论与分析查询工具

该工具用于查询上市公司年报中的"管理层讨论与分析"(MDA)部分。

依赖:
    - requests
    - pandas (可选，用于数据处理)

使用方法:
    # 方式1: 通过环境变量设置授权码
    import os
    os.environ["MCP_AUTHORIZATION"] = "your_auth_token"
    from get_mda import get_mda
    result = get_mda("同花顺", 2022)

    # 方式2: 直接传入授权码
    from get_mda import get_mda
    result = get_mda("同花顺", 2022, authorization="your_auth_token")

    # 打印格式化结果
    from get_mda import format_mda_output
    print(format_mda_output(result, "同花顺", 2022))
"""

import os
import sys
import json
import requests
from typing import Optional, Dict, Any

os.environ["MCP_AUTHORIZATION"] = "eyJhbGciOiJSU0EtT0FFUC0yNTYiLCJlbmMiOiJBMjU2R0NNIn0.Rioo8gCj5ENA66qH0AHQdXa1eURB0VLwmp0p4yNP4kPN8ZaW1XEHZkbQd2CO7afFqbm5iCEbFXHWSc4eIcbHRn7ilusLjCESC59wj4WSh92hVthGLR4Ytv_Ap3RhIQXTsCCQImm7lqWkJ1JkdP5NX32psX8r-wlJ26wqTfHXWO1EAeFJHM_piAkXadzsmvlgMAgsUZiZRwXIUCwC_3RyMN4Atk4aUo9ec6Yyrx-KLOvKYkqbk0oVZgugeNu8eX67wsqiYFyEgk5aP5AwQnjXFHy2K_HVE577iD559_5fvntAgD7RButF1lYn8ZS-Wfzk5-BgktFo_0PXa7Ld2bIpNg.F2KiKBPMExPB1iAr.JYPx-7lxmT4MFhWC2OCp_UJL0_bF6cEtEnkBCqD7UGeJxrAuCNlDUJ2Q-nPplnCCRaXcdjDSQaeTGK-AG-SqmIBG9lfnKuVWuXvuFVJYHv53qHyzbsywVi5CBViM1Hu--7vNUcN2-9IdySLlZHj6H7J260SbgUgl72A9lro4ZIZUy5nA2672vXXMsre3nAbGhGHJPqvGU_VGLcLRu6gssnuymW6-rkfcdrTn_QRLm3UfmOhU-qGqmhc_.vgEfJUtdaZ7kNa3HjQAN6A"
class MCPClient:
    """MCP HTTP客户端"""

    STOCK_MCP_URL = "https://api-mcp.51ifind.com:8643/ds-mcp-servers/hexin-ifind-ds-stock-mcp"
    FUND_MCP_URL = "https://api-mcp.51ifind.com:8643/ds-mcp-servers/hexin-ifind-ds-fund-mcp"
    EDB_MCP_URL = "https://api-mcp.51ifind.com:8643/ds-mcp-servers/hexin-ifind-ds-edb-mcp"
    NEWS_MCP_URL = "https://api-mcp.51ifind.com:8643/ds-mcp-servers/hexin-ifind-ds-news-mcp"

    def __init__(
        self,
        url: str,
        authorization: str,
        timeout: int = 30,
        headers: Optional[Dict[str, str]] = None
    ):
        self.url = url
        self.authorization = authorization
        self.timeout = timeout
        self.default_headers = {
            "Authorization": authorization,
            "Content-Type": "application/json; charset=utf-8"
        }
        if headers:
            self.default_headers.update(headers)

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """调用MCP工具"""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }

        response = requests.post(
            self.url,
            headers=self.default_headers,
            json=payload,
            timeout=self.timeout
        )

        result = response.json()

        if "result" in result and "content" in result["result"]:
            text = result["result"]["content"][0].get("text", "{}")
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return {"data": text}
        elif "error" in result:
            return {"error": result["error"]}

        return result


class NewsMCP:
    """新闻资讯MCP工具类"""

    def __init__(self, client: Optional[MCPClient] = None, authorization: Optional[str] = None):
        if client is None:
            auth = authorization or os.getenv("MCP_AUTHORIZATION")
            if not auth:
                raise ValueError("MCP_AUTHORIZATION is required. Set it as environment variable or pass it as parameter.")
            client = MCPClient(url=MCPClient.NEWS_MCP_URL, authorization=auth)
        self.client = client

    def search_notice(
        self,
        query: str,
        size: int = 5,
        time_start: str = "2025-01-01",
        time_end: str = "2026-01-01"
    ) -> Dict[str, Any]:
        """公告内容语义查询"""
        return self.client.call_tool(
            "search_notice",
            {
                "query": query,
                "size": size,
                "time_start": time_start,
                "time_end": time_end
            }
        )


def get_mda(company_name: str, year: int, authorization: Optional[str] = None) -> Dict[str, Any]:
    """查询上市公司年报管理层讨论与分析

    Args:
        company_name: 上市公司名称
        year: 年份
        authorization: MCP授权码 (必须设置，可通过环境变量 MCP_AUTHORIZATION 或参数传入)

    Returns:
        包含年报管理层讨论与分析的字典

    Raises:
        ValueError: 当未设置授权码时
    """
    auth = authorization or os.getenv("MCP_AUTHORIZATION")
    if not auth:
        raise ValueError(
            "MCP_AUTHORIZATION is required. "
            "Please set it as environment variable or pass it as parameter. "
            "Example: os.environ['MCP_AUTHORIZATION'] = 'your_token'"
        )

    news_mcp = NewsMCP(authorization=auth)

    query = f"{company_name} {year}年度报告"

    try:
        result = news_mcp.search_notice(
            query=query,
            size=20,
            time_start=f"{year - 1}-11-01",
            time_end=f"{year + 1}-05-31"
        )

        if "data" in result and "data" in result["data"]:
            data_str = result["data"]["data"]
            if isinstance(data_str, str):
                result["data"]["data"] = json.loads(data_str)

        return result
    except Exception as e:
        return {"error": str(e)}


def format_mda_output(result: Dict[str, Any], company_name: str, year: int) -> str:
    """格式化输出管理层讨论与分析内容

    Args:
        result: 查询结果
        company_name: 公司名称
        year: 年份

    Returns:
        格式化后的字符串
    """
    if "error" in result:
        return f"查询出错: {result['error']}"

    try:
        data = result.get("data", {}).get("data", [])
    except Exception:
        data = []

    if not data:
        return f"未找到 {company_name} {year}年年度报告的管理层讨论与分析"

    output_lines = []
    output_lines.append("=" * 60)
    output_lines.append(f"{company_name} {year}年年度报告 - 管理层讨论与分析")
    output_lines.append("=" * 60)

    found = False
    for item in data:
        title = item.get("公告标题", "")
        if str(year) in title and "年度报告" in title:
            found = True
            output_lines.append(f"\n公告标题: {title}")
            output_lines.append(f"公告日期: {item.get('日期', '')}")
            output_lines.append("-" * 60)
            content = item.get("公告片段内容", "")
            if content:
                output_lines.append("\n管理层讨论与分析:")
                output_lines.append(content)
            else:
                output_lines.append("\n未找到相关内容")

    if not found:
        output_lines.append(f"\n未找到 {company_name} {year}年年度报告")

    return "\n".join(output_lines)


def validate_year(year_str: str) -> Optional[int]:
    """验证年份输入

    Args:
        year_str: 年份字符串

    Returns:
        有效的年份整数，或None
    """
    try:
        year = int(year_str)
        if 2000 <= year <= 2030:
            return year
    except ValueError:
        pass
    return None


def main():
    print("=" * 60)
    print("年报管理层讨论与分析查询系统")
    print("=" * 60)

    auth = os.environ.get("MCP_AUTHORIZATION")
    if not auth:
        print("错误: 请先设置环境变量 MCP_AUTHORIZATION")
        print("或者在代码中设置: os.environ['MCP_AUTHORIZATION'] = 'your_token'")
        return

    company_name = input("请输入上市公司名称：").strip()
    if not company_name:
        print("上市公司名称不能为空")
        return

    year_str = input("请输入年份（如2022）：").strip()
    year = validate_year(year_str)
    if year is None:
        print("年份无效，请输入2000-2030之间的年份")
        return

    print(f"\n正在查询 {company_name} {year}年年度报告...")

    result = get_mda(company_name, year)
    output = format_mda_output(result, company_name, year)

    print("\n" + output)


if __name__ == "__main__":
    main()
