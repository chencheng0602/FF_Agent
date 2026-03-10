"""LLM 调用接口

基于 DeepSeek API 的大语言模型调用工具

依赖:
    openai: pip install openai

使用方法:
    from LLM import chat

    # 简单调用
    result = chat("你好，请介绍一下自己")

    # 带 system prompt
    result = chat("你是一个专业的金融分析师", "分析一下同花顺2022年的年报")

    # 带历史消息
    messages = [
        {"role": "system", "content": "你是一个助手"},
        {"role": "user", "content": "你好"}
    ]
    result = chat_with_history(messages, "今天天气怎么样")
"""

import os
from typing import Optional, List, Dict
from openai import OpenAI

DEFAULT_API_KEY = "sk-d7b49c4ab79e4a8095216feae3541b2d"
DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"


class LLMClient:
    """LLM 客户端"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        self.api_key = api_key or os.environ.get("DEEPSEEK_API_KEY", DEFAULT_API_KEY)
        self.base_url = base_url or os.environ.get("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL)
        self.model = model or DEFAULT_MODEL
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def chat(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        stream: bool = False
    ) -> Dict:
        """简单的单轮对话

        Args:
            user_message: 用户消息
            system_prompt: 系统提示词（可选）
            temperature: 温度参数 (0-2)
            stream: 是否流式输出

        Returns:
            包含回复内容和token使用信息的字典
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_message})

        return self._create_completion(messages, temperature, stream)

    def chat_with_history(
        self,
        messages: List[Dict[str, str]],
        new_message: str,
        temperature: float = 0.7,
        stream: bool = False
    ) -> Dict:
        """带历史消息的多轮对话

        Args:
            messages: 历史消息列表
            new_message: 新增的用户消息
            temperature: 温度参数 (0-2)
            stream: 是否流式输出

        Returns:
            包含回复内容和token使用信息的字典
        """
        messages = messages + [{"role": "user", "content": new_message}]
        return self._create_completion(messages, temperature, stream)

    def _create_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        stream: bool
    ) -> Dict:
        """创建对话完成"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            stream=stream
        )

        if stream:
            return response
        
        usage = response.usage
        return {
            "content": response.choices[0].message.content,
            "prompt_tokens": usage.prompt_tokens if usage else 0,
            "completion_tokens": usage.completion_tokens if usage else 0,
            "total_tokens": usage.total_tokens if usage else 0
        }


_default_client = None


def get_client() -> LLMClient:
    """获取默认客户端实例"""
    global _default_client
    if _default_client is None:
        _default_client = LLMClient()
    return _default_client


def chat(
    system_prompt: Optional[str] = None,
    user_message: Optional[str] = None,
    temperature: float = 0.7,
    stream: bool = False
) -> Dict:
    """简单的对话接口

    Args:
        system_prompt: 系统提示词（可选）
        user_message: 用户消息
        temperature: 温度参数 (0-2)
        stream: 是否流式输出

    Returns:
        包含回复内容和token使用信息的字典: {"content": str, "prompt_tokens": int, "completion_tokens": int, "total_tokens": int}

    使用示例:
        # 方式1: 只有用户消息
        result = chat(user_message="你好")

        # 方式2: 有系统提示和用户消息
        result = chat("你是一个诗人", "写一首关于春天的诗")
    """
    # 兼容旧调用方式：如果第一个参数不是 system_prompt（是 user_message）
    if system_prompt and user_message is None:
        user_message = system_prompt
        system_prompt = None
    elif system_prompt and user_message:
        pass  # 正常情况
    elif user_message is None:
        raise ValueError("user_message cannot be None")

    client = get_client()
    return client.chat(user_message, system_prompt, temperature, stream)


def chat_with_history(
    messages: List[Dict[str, str]],
    new_message: str,
    temperature: float = 0.7,
    stream: bool = False
) -> str:
    """带历史消息的对话接口

    Args:
        messages: 历史消息列表
        new_message: 新增的用户消息
        temperature: 温度参数 (0-2)
        stream: 是否流式输出

    Returns:
        LLM 回复内容

    使用示例:
        messages = [
            {"role": "system", "content": "你是一个助手"},
            {"role": "user", "content": "你好"}
        ]
        result = chat_with_history(messages, "今天天气怎么样")
    """
    client = get_client()
    return client.chat_with_history(messages, new_message, temperature, stream)


if __name__ == "__main__":
    # 简单测试
    print("=== 测试1: 只有用户消息 ===")
    result = chat(user_message="你好")
    print(result)

    print("\n=== 测试2: 有系统提示 ===")
    result = chat("你是一个诗人", "写一首关于春天的诗")
    print(result)

    print("\n=== 测试3: 带历史消息 ===")
    messages = [
        {"role": "system", "content": "你是一个专业的金融分析师"},
        {"role": "user", "content": "同花顺的主营业务是什么？"}
    ]
    result = chat_with_history(messages, "2022年它的营收情况如何？")
    print(result)
