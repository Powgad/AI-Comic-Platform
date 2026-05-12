from anthropic import Anthropic
from typing import List, Dict, Optional
from src.core.config import settings
import json

class AIService:
    """AI服务"""

    def __init__(self):
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.ANTHROPIC_MODEL

    async def chat(
        self,
        messages: List[Dict],
        system_prompt: Optional[str] = None,
        max_tokens: int = 1024
    ) -> str:
        """发送聊天请求"""
        try:
            # 构建请求
            kwargs = {
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": messages
            }

            if system_prompt:
                kwargs["system"] = system_prompt

            # 调用API
            response = self.client.messages.create(**kwargs)

            # 提取响应文本
            return response.content[0].text

        except Exception as e:
            print(f"AI API调用失败: {str(e)}")
            raise Exception(f"AI服务暂时不可用: {str(e)}")

    async def generate_storyboard(
        self,
        novel_content: str,
        style: str = "现代漫画"
    ) -> Dict:
        """生成分镜脚本"""
        system_prompt = """你是一个专业的漫剧分镜设计师。
请根据提供的小说内容，生成详细的分镜脚本。

输出格式要求：
- 使用JSON格式
- 包含场景编号、画面描述、角色动作、对白、镜头角度等信息
- 每个场景要有清晰的视觉描述
- 对白要简洁有力
- 镜头语言要专业

示例格式：
{
  "scenes": [
    {
      "scene_id": 1,
      "setting": "教室",
      "description": "阳光透过窗户洒在课桌上",
      "characters": ["主角A", "主角B"],
      "actions": "主角A正在专注地看书，主角B从门口走进来",
      "dialogue": "主角B: 嘿，你在看什么？",
      "camera_angle": "中景"
    }
  ]
}"""

        user_message = f"""请为以下小说内容生成分镜脚本，风格：{style}

小说内容：
{novel_content[:3000]}"""

        try:
            messages = [{"role": "user", "content": user_message}]
            response = await self.chat(messages, system_prompt, max_tokens=2000)

            # 尝试解析JSON响应
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # 如果JSON解析失败，返回纯文本
                return {"raw_response": response, "format": "text"}

        except Exception as e:
            raise Exception(f"生成分镜失败: {str(e)}")

    async def generate_character(
        self,
        character_name: str,
        description: str,
        style: str = "现代动漫风格"
    ) -> str:
        """生成角色描述（用于图片生成）"""
        system_prompt = """你是一个专业的角色设计师。
根据提供的角色信息和描述，生成详细的角色视觉描述。

描述要包括：
- 外貌特征（发型、发色、眼睛、身材等）
- 服装风格和细节
- 表情和气质
- 标志性特征

输出要简洁但详细，适合作为AI图片生成的提示词。"""

        user_message = f"""角色姓名：{character_name}
风格：{style}
原始描述：{description}

请生成详细的视觉描述："""

        try:
            messages = [{"role": "user", "content": user_message}]
            response = await self.chat(messages, system_prompt, max_tokens=500)
            return response

        except Exception as e:
            raise Exception(f"生成角色描述失败: {str(e)}")

    async def generate_scene(
        self,
        scene_description: str,
        style: str = "现代漫画"
    ) -> str:
        """生成场景描述（用于图片生成）"""
        system_prompt = """你是一个专业的场景设计师。
根据提供的场景描述，生成详细的场景视觉描述。

描述要包括：
- 整体氛围和色调
- 背景细节（建筑、自然、室内装饰等）
- 光线和阴影效果
- 视觉焦点

输出要简洁但详细，适合作为AI图片生成的提示词。"""

        user_message = f"""场景描述：{scene_description}
风格：{style}

请生成详细的视觉描述："""

        try:
            messages = [{"role": "user", "content": user_message}]
            response = await self.chat(messages, system_prompt, max_tokens=500)
            return response

        except Exception as e:
            raise Exception(f"生成场景描述失败: {str(e)}")

    async def chat_assistant(
        self,
        project_context: str,
        user_message: str,
        chat_history: List[Dict]
    ) -> str:
        """AI创作助手对话"""
        system_prompt = """你是一个专业的漫剧创作助手。
你的职责是：
1. 回答用户关于漫剧创作的问题
2. 提供创作建议和灵感
3. 帮助用户完善剧情、角色、场景
4. 保持专业、友好、鼓励的语气

当前项目上下文：
""" + project_context

        # 构建消息历史
        messages = []
        for msg in chat_history[-10:]:  # 只保留最近10条消息
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        # 添加当前用户消息
        messages.append({
            "role": "user",
            "content": user_message
        })

        try:
            response = await self.chat(messages, system_prompt, max_tokens=1500)
            return response

        except Exception as e:
            raise Exception(f"AI助手回复失败: {str(e)}")

# 全局实例
ai_service = AIService()