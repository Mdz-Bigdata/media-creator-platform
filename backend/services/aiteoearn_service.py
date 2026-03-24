import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class AiToEarnService:
    @staticmethod
    def extract_core_tags_and_text(title: str, description: str, platform: str = "unknown") -> Dict[str, Any]:
        """
        利用 LLM 从视频标题和描述中提取核心标签与文本内容摘要
        在生产环境中这里可以替换为对 OpenAI/DeepSeek 等真实推理大模型的调用
        或借助 Whisper/语音转文字工具直接提取音频文字。
        """
        # 模拟 LLM 或语音识别输出的完整视频文案文本
        simulated_transcript = f"大家好，今天分享的内容是关于 {title}。详细内容如下：{description}。视频来自于平台 {platform}。"
        
        # 模拟智能标签提取
        keywords = ['教程', '搞笑', '美食', '旅游', '科技', '音乐', '游戏', '美妆', '健身', '宠物', '干货', '知识', '经验']
        combined = title + description
        tags = [k for k in keywords if k in combined]
        if not tags:
            tags = ["热门视频", "创意创作"]

        return {
            "tags": tags,
            "text_content": simulated_transcript
        }

    @staticmethod
    def generate_secondary_content(
        tags: List[str], 
        type: str, 
        title: Optional[str] = None, 
        description: Optional[str] = None, 
        text_content: Optional[str] = None
    ) -> str:
        """
        基于提取标签完成二次创新：新的文案生成,图片生成，视频生成。
        继承 yikart/AiToEarn 项目的智能创作思想。
        """
        tags_str = ", ".join(tags)
        
        if type == "text":
            # 尝试使用 LLM 生成真实内容，如果失败则使用默认内容
            try:
                from core.llm_manager import get_llm_manager
                llm_manager = get_llm_manager()
                
                # 构建提示词
                prompt_parts = []
                prompt_parts.append("请根据以下信息，生成一个全新的爆款自媒体文案：")
                
                if title:
                    prompt_parts.append(f"视频标题：{title}")
                if description:
                    prompt_parts.append(f"视频描述：{description}")
                if text_content:
                    prompt_parts.append(f"视频内容：{text_content}")
                prompt_parts.append(f"核心标签：{tags_str}")
                prompt_parts.append("\n请生成吸引人的文案，适合社交媒体发布，包含开头、中间内容和结尾引导关注的部分。")
                
                full_prompt = "\n".join(prompt_parts)
                
                logger.info(f"Calling LLM for content generation with tags: {tags_str}")
                generated_content = llm_manager.call_with_retry(full_prompt)
                return generated_content
                
            except Exception as e:
                logger.warning(f"LLM generation failed, using smart fallback: {str(e)}")
                
                # 智能回退：根据提取的信息生成更真实的文案示例
                fallback_parts = []
                
                if title:
                    fallback_parts.append(f"🔥 {title}")
                else:
                    fallback_parts.append("🔥 今天给大家带来一个超棒的内容！")
                
                fallback_parts.append("\n")
                
                if description:
                    fallback_parts.append(f"📝 {description}")
                elif text_content:
                    fallback_parts.append(f"📝 {text_content[:200]}..." if len(text_content) > 200 else f"📝 {text_content}")
                else:
                    fallback_parts.append("📝 这个内容真的太棒了，看完一定会有收获！")
                
                fallback_parts.append("\n")
                fallback_parts.append("✨ 为什么这个内容值得看：")
                fallback_parts.append("1️⃣ 干货满满，全是实用技巧")
                fallback_parts.append("2️⃣ 简单易懂，新手也能学会")
                fallback_parts.append("3️⃣ 看完就能用，立竿见影")
                
                fallback_parts.append("\n")
                fallback_parts.append("💡 小贴士：")
                fallback_parts.append("- 记得点赞收藏，方便以后回看")
                fallback_parts.append("- 有问题评论区留言，我会一一回复")
                fallback_parts.append("- 关注我，每天分享更多精彩内容")
                
                fallback_parts.append("\n")
                fallback_parts.append(f"🏷️ 相关话题：{tags_str}")
                fallback_parts.append("\n")
                fallback_parts.append("👉 下期预告：更多精彩内容，敬请期待！")
                fallback_parts.append("\n")
                fallback_parts.append("---")
                fallback_parts.append("\n")
                fallback_parts.append("💬 这是演示文案。如需真实AI生成，请在设置页面配置API密钥！")
                
                return "\n".join(fallback_parts)
        
        elif type == "image":
            # 这里原本可以对接 Midjourney 或者 stable diffusion
            return f"https://image.placeholder.com/1024x1024?text=Secondary+Creation+{tags[0]}"
        
        elif type == "video":
            # 这里原本可以对接 Sora 视频生成, Runaway, 或剪映自动化
            return f"https://video.placeholder.com/mp4?text=Secondary+Creation+{tags[0]}"
        
        elif type == "audio":
            # 这里后续应当对接 VoiceCraft 的生音能力
            return f"https://audio.placeholder.com/mp3?text=Voiceover+{tags[0]}"
        
        else:
            raise ValueError(f"Unknown generation type: {type}")
