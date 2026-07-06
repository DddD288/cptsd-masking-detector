# -*- coding: utf-8 -*-
"""
CPTSD 语言掩盖识别系统 · 命令行原型 v0.1

运行前:
  pip install anthropic
  export ANTHROPIC_API_KEY="你的key"    (Windows: set ANTHROPIC_API_KEY=你的key)
运行:
  python cptsd_chat.py

对话中输入:
  /整理   -> 请求一次阶段性观察整理
  /退出   -> 结束对话(结束前会自动给出整理)
"""

import os
import sys
import anthropic

MODEL = "claude-sonnet-4-6"          # 也可以换成其他模型
PROMPT_FILE = "system_prompt.md"     # 系统提示词从文件读取,改提示词不用改代码


def load_system_prompt() -> str:
    """读取系统提示词文件。项目的核心逻辑都在那个文件里。"""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, PROMPT_FILE)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def chat():
    client = anthropic.Anthropic()   # 自动读取环境变量 ANTHROPIC_API_KEY
    system_prompt = load_system_prompt()
    history = []                     # 完整对话历史,每次请求都要带上(API 无记忆)

    print("=" * 50)
    print("  你好,这里可以随便聊聊,想到什么说什么。")
    print("  输入 /整理 获取阶段性观察;输入 /退出 结束。")
    print("  (本工具不提供诊断,详见 README)")
    print("=" * 50)

    while True:
        try:
            user_input = input("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见,照顾好自己。")
            break

        if not user_input:
            continue

        if user_input == "/退出":
            user_input = "我要结束这次对话了。请给我一份当前的观察整理。"
        elif user_input == "/整理":
            user_input = "请给我一份阶段性的观察整理。"

        history.append({"role": "user", "content": user_input})

        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=1500,
                system=system_prompt,
                messages=history,
            )
        except anthropic.APIError as e:
            print(f"\n[API 错误] {e}")
            print("检查网络和 ANTHROPIC_API_KEY 是否设置正确。")
            history.pop()            # 失败的这条不留在历史里
            continue

        reply = "".join(
            block.text for block in response.content if block.type == "text"
        )
        history.append({"role": "assistant", "content": reply})

        print(f"\n系统: {reply}")

        if "结束这次对话" in user_input:
            print("\n再见,照顾好自己。")
            break


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("请先设置环境变量 ANTHROPIC_API_KEY")
        sys.exit(1)
    chat()
