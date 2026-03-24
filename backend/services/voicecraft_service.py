import logging
import os
import asyncio
from pathlib import Path
import edge_tts

logger = logging.getLogger(__name__)

async def generate_real_speech(text: str, file_path: str, voice: str = "zh-CN-XiaoxiaoNeural") -> str:
    """使用 edge-tts 生成真实的语音音频文件"""
    Path(os.path.dirname(file_path)).mkdir(parents=True, exist_ok=True)
    
    # 清理可能导致 TTS 失败的特殊字符
    clean_text = text.replace('\n', ' ').strip()
    if not clean_text:
        clean_text = "生成文案为空，无法朗读"
        
    communicate = edge_tts.Communicate(clean_text, voice)
    await communicate.save(file_path)
    return file_path

class VoiceCraftService:
    @staticmethod
    async def generate_voice(text: str, emotion: str = "neutral", speaker_id: str = "default") -> str:
        """
        利用 TTS 生成配音音频。
        (此处使用 edge-tts 作为真实的语音生成引擎)
        """
        logger.info(f"Using TTS to synthesis: {text[:50]}... [speaker: {speaker_id}]")
        
        from core.path_utils import get_data_directory
        audio_dir = get_data_directory() / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        # edge-tts 默认生成 mp3，为了兼容前端播放，我们可以使用 mp3 格式
        audio_file = audio_dir / f"voicecraft_{speaker_id}.mp3"
        
        # 选择声音，可以根据 speaker_id 或 emotion 映射不同的声音
        # zh-CN-XiaoxiaoNeural (女), zh-CN-YunxiNeural (男), zh-CN-YunjianNeural (男)
        voice = "zh-CN-XiaoxiaoNeural"
        if speaker_id == "male":
            voice = "zh-CN-YunxiNeural"
            
        await generate_real_speech(text, str(audio_file), voice)
        
        # 返回可以访问的URL
        return f"/api/v1/media-creator/audio/{speaker_id}"
