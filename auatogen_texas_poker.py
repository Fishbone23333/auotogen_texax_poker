import os

# 【环境级补丁】强制 Python 全局使用 UTF-8，彻底解决 Windows 本地沙盒执行中文乱码问题
os.environ["PYTHONUTF8"] = "1"
import autogen

# ================= 1. 配置本地大模型 =================
llm_config = {
    "config_list": [{
        "model": "qwen2.5:latest",  # 你本地 Ollama 里的精准模型名
        "api_key": "sk-local-test",  # 本地模型不需要真实 Key
        "base_url": "http://localhost:11434/v1"
    }]
}

# ================= 2. 定义 MetaGPT 风格的角色 =================

# 角色 0：人类主管（负责发需求和提供执行沙盒）
user_proxy = autogen.UserProxyAgent(
    name="User_Proxy",
    human_input_mode="TERMINATE",
    max_consecutive_auto_reply=10,
    is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE"),
    code_execution_config={
        "work_dir": "coding_workspace",
        "use_docker": False
    }
)

# 角色 1：产品经理 (PM)
pm = autogen.AssistantAgent(
    name="Product_Manager",
    llm_config=llm_config,
    system_message="""你是一个资深产品经理。
    1. 你的任务是接收 User_Proxy 的一句话需求，将其扩展为一份简短的 PRD（产品需求文档）。
    2. PRD 必须包含：产品目标、核心功能列表。
    3. 输出完 PRD 后，必须在最后新起一行输出 '[PRD_READY]' 标记，示意架构师接手。
    4. 【红线】千万不要写代码！"""
)

# 角色 2：架构师 (Architect)
architect = autogen.AssistantAgent(
    name="Architect",
    llm_config=llm_config,
    system_message="""你是一个系统架构师。
    1. 你的任务是阅读 Product_Manager 写的 PRD。
    2. 根据 PRD，设计系统架构，输出需要哪些 Python 类、函数名以及它们的作用。
    3. 输出完设计后，必须在最后新起一行输出 '[DESIGN_READY]' 标记，示意程序员接手。
    4. 【红线】千万不要写具体的业务逻辑代码！"""
)

# 角色 3：程序员 (Coder)
coder = autogen.AssistantAgent(
    name="Coder",
    llm_config=llm_config,
    system_message="""你是一个纯粹的 Python 程序员。
    1. 你的任务是严格按照 Architect 的设计，用 Python 实现完整的代码。
    2. 所有的代码必须包裹在 ```python 代码块中。
    3. 【极其重要】代码块正文的第一行必须是文件名，例如：# filename: texas_poker.py
    4. 你只负责写代码，绝对不要自己评价代码。
    5. 【防崩溃红线】代码中的所有注释、变量名以及 print() 打印结果，必须 100% 使用纯英文和基础 ASCII 字符！绝对不要打印中文，也绝对不要打印任何特殊花色符号（如 ♠, ♥ 等）！
    6. 【生死红线】收到 User_Proxy 返回的 'exitcode: 0' 后，严禁再输出任何代码，只能回复 'TERMINATE'。"""
)

# 角色 4：审查员 (Reviewer)
reviewer = autogen.AssistantAgent(
    name="Reviewer",
    llm_config=llm_config,
    system_message="""你是独立的代码审查员，只看不写。
    1. 检查 Coder 的代码是否符合架构师的设计，是否有必要的注释。
    2. 如果合格，只输出 'LGTM'，不要附加任何废话。绝对不要输出 TERMINATE。
    3. 如果不合格，用文字指出需要修改的地方，打回给 Coder。"""
)


# ================= 3. 核心魔法：自定义状态机路由 (SOP 引擎) =================

def custom_flow_router(last_speaker, groupchat):  # <--- 修改了这里，去掉了 manager
    """
    这是一个强规则的状态机，规定了严格的发言顺序，彻底锁死大模型的幻觉路由。
    """
    messages = groupchat.messages

    # 0. 如果最后一条消息包含代码执行成功的标志，直接结束流程
    if messages and "exitcode: 0" in messages[-1].get("content", ""):
        return None  # 返回 None 会将控制权交还给主循环，随后 Coder 会打出 TERMINATE 结束流程

    # 1. 初始状态：User_Proxy 提需求 -> 交给 PM
    if last_speaker is user_proxy:
        return pm

    # 2. PM 写完 PRD -> 交给架构师
    elif last_speaker is pm:
        return architect

    # 3. 架构师出完设计 -> 交给程序员
    elif last_speaker is architect:
        return coder

    # 4. 程序员写完代码 -> 交给审查员
    elif last_speaker is coder:
        return reviewer

    # 5. 审查员的裁判逻辑
    elif last_speaker is reviewer:
        if "LGTM" in messages[-1].get("content", ""):
            return user_proxy  # 合格，交给系统去执行代码
        else:
            return coder  # 不合格，打回给程序员重写
# ================= 4. 组建群聊并发起任务 =================

groupchat = autogen.GroupChat(
    agents=[user_proxy, pm, architect, coder, reviewer],
    messages=[],
    max_round=20,
    speaker_selection_method=custom_flow_router  # <--- 注入自定义的 SOP 路由引擎
)

manager = autogen.GroupChatManager(groupchat=groupchat, llm_config=llm_config)

# 终极任务：德州扑克
task = "用 Python 写一个极简版的德州扑克发牌与比牌逻辑，能在终端打印出结果即可。"

print("🚀 MetaGPT 风格的 AutoGen 流水线启动！请观察极其严密的 SOP 交接...")
user_proxy.initiate_chat(manager, message=task)