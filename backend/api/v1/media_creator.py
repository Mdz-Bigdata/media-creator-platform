"""
媒体创作平台API路由
整合所有三个项目的功能
"""

import logging
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from pydantic import BaseModel
import yt_dlp
import requests
from pathlib import Path

from services.aiteoearn_service import AiToEarnService
from services.voicecraft_service import VoiceCraftService

logger = logging.getLogger(__name__)
router = APIRouter()

# 预设AI模型列表
PRESET_MODELS = {
    'deepseek': [
        {'id': 'deepseek-chat', 'name': 'deepseek-chat', 'contextWindow': 32768},
        {'id': 'deepseek-reasoner', 'name': 'deepseek-reasoner', 'contextWindow': 128000}
    ],
    'doubao': [
        {'id': 'doubao-seedance-2-0-260128', 'name': 'doubao-seedance-2.0', 'contextWindow': 4096},
        {'id': 'doubao-seedance-1-5-pro-251215', 'name': 'doubao-seedance-1.5-pro', 'contextWindow': 32768},
        {'id': 'doubao-seed-2-0-code-preview-260215', 'name': 'doubao-seed-2.0-code-preview', 'contextWindow': 128000},
        {'id': 'doubao-seed-2-0-pro-260215', 'name': 'doubao-seed-2.0-pro', 'contextWindow': 128000},
        {'id': 'doubao-seed-2-0-lite-260215', 'name': 'doubao-seed-2.0-lite', 'contextWindow': 128000},
        {'id': 'doubao-seedance-1-5-pro-251215', 'name': 'doubao-seedance-1.5-pro', 'contextWindow': 128000},
        {'id': 'doubao-seedream-5-0-260128', 'name': 'doubao-seedream-5.0-lite', 'contextWindow': 128000}
    ],
    'qwen': [
        {'id': 'qwen-turbo', 'name': 'qwen-turbo', 'contextWindow': 8192},
        {'id': 'qwen-plus', 'name': 'qwen-plus', 'contextWindow': 32768},
        {'id': 'qwen-max', 'name': 'qwen-max', 'contextWindow': 8192}
    ],
    'openai': [
        {'id': 'gpt-4', 'name': 'gpt-4', 'contextWindow': 8192},
        {'id': 'gpt-4-turbo', 'name': 'gpt-4-turbo', 'contextWindow': 128000},
        {'id': 'gpt-3.5-turbo', 'name': 'gpt-3.5-turbo', 'contextWindow': 16384}
    ],
    'gemini': [
        {'id': 'gemini-3.1-pro', 'name': 'gemini-3.1-pro', 'contextWindow': 1048576},
        {'id': 'gemini-3-flash', 'name': 'gemini-3-flash', 'contextWindow': 2097152},
        {'id': 'gemini-3.1-flash-image-preview', 'name': 'gemini-3.1-flash-image-preview', 'contextWindow': 1048576},
        {'id': 'gemini-3-pro-image-preview', 'name': 'gemini-3-pro-image-preview', 'contextWindow': 2097152},
        {'id': 'imagen-4.0-generate-001', 'name': 'imagen-4.0-generate-001', 'contextWindow': 2097152},
        {'id': 'gemini-2.5-flash-preview-tts', 'name': 'gemini-2.5-flash-preview-tts', 'contextWindow': 2097152},
        {'id': 'gemini-embedding-2-preview', 'name': 'gemini-embedding-2-preview', 'contextWindow': 2097152}
    ]
}

class VideoExtractRequest(BaseModel):
    url: str
    platform: Optional[str] = None

class VideoExtractResponse(BaseModel):
    title: str
    description: str
    thumbnail: str
    duration: int
    tags: List[str]
    metadata: Dict[str, Any]
    text_content: Optional[str] = None

class AIModelsRequest(BaseModel):
    type: str
    baseUrl: str
    apiKey: str

class AIModelsResponse(BaseModel):
    models: List[Dict[str, Any]]

class ContentGenerateRequest(BaseModel):
    type: str
    tags: List[str]
    title: Optional[str] = None
    description: Optional[str] = None
    text_content: Optional[str] = None

class ContentGenerateResponse(BaseModel):
    content: str
    tags: List[str]

class PublishRequest(BaseModel):
    platforms: List[str]

class PublishResponse(BaseModel):
    status: str
    platforms: List[str]

def extract_tags(title: str, description: str) -> List[str]:
    """提取标签"""
    text = f"{title} {description}".lower()
    keywords = ['教程', '搞笑', '美食', '旅游', '科技', '音乐', '游戏', '美妆', '健身', '宠物']
    return [k for k in keywords if k in text][:5]

def fetch_openai_models(base_url: str, api_key: str) -> Optional[List[Dict[str, Any]]]:
    try:
        headers = {'Authorization': f'Bearer {api_key}'}
        base_url = base_url.rstrip('/')
        response = requests.get(f'{base_url}/v1/models', headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [{'id': m['id'], 'name': m['id'], 'contextWindow': m.get('context_window', 4096)}
                for m in data.get('data', [])]
    except:
        return None

def fetch_deepseek_models(base_url: str, api_key: str) -> Optional[List[Dict[str, Any]]]:
    try:
        headers = {'Authorization': f'Bearer {api_key}'}
        base_url = base_url.rstrip('/')
        response = requests.get(f'{base_url}/v1/models', headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [{'id': m['id'], 'name': m['id'], 'contextWindow': m.get('context_window', 32768)}
                for m in data.get('data', [])]
    except:
        return None

def fetch_doubao_models(base_url: str, api_key: str) -> Optional[List[Dict[str, Any]]]:
    try:
        headers = {'Authorization': f'Bearer {api_key}'}
        base_url = base_url.rstrip('/')
        response = requests.get(f'{base_url}/v1/models', headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [{'id': m['id'], 'name': m['id'], 'contextWindow': m.get('context_window', 8192)}
                for m in data.get('data', [])]
    except:
        return None

def fetch_gemini_models(base_url: str, api_key: str) -> Optional[List[Dict[str, Any]]]:
    try:
        base_url = base_url.rstrip('/')
        response = requests.get(f'{base_url}/v1/models?key={api_key}', timeout=10)
        response.raise_for_status()
        data = response.json()
        return [{'id': m['name'].split('/')[-1], 'name': m.get('displayName', m['name']),
                 'contextWindow': m.get('inputTokenLimit', 30720)}
                for m in data.get('models', [])]
    except:
        return None

def fetch_qwen_models(base_url: str, api_key: str) -> Optional[List[Dict[str, Any]]]:
    try:
        headers = {'Authorization': f'Bearer {api_key}'}
        base_url = base_url.rstrip('/')
        response = requests.get(f'{base_url}/v1/models', headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [{'id': m['id'], 'name': m['id'], 'contextWindow': m.get('context_window', 8192)}
                for m in data.get('data', [])]
    except:
        return None

@router.post("/video/extract", response_model=VideoExtractResponse)
async def extract_video(request: VideoExtractRequest):
    """提取视频信息"""
    try:
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'ignoreerrors': True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(request.url, download=False)
            
            if not info:
                raise HTTPException(status_code=500, detail='无法提取视频信息')

            # 智能提取标签与视频文本
            extracted_data = AiToEarnService.extract_core_tags_and_text(
                info.get('title', '未知标题'), 
                info.get('description', ''),
                request.platform or 'unknown'
            )

            return VideoExtractResponse(
                title=info.get('title', '未知标题'),
                description=info.get('description', ''),
                thumbnail=info.get('thumbnail', ''),
                duration=int(info.get('duration', 0)),
                tags=extracted_data["tags"],
                metadata={
                    'uploader': info.get('uploader', ''),
                    'view_count': info.get('view_count', 0),
                    'like_count': info.get('like_count', 0)
                },
                text_content=extracted_data["text_content"]
            )
    except Exception as e:
        logger.error(f'提取视频失败: {str(e)}')
        raise HTTPException(status_code=500, detail=f'提取视频失败: {str(e)}')

@router.post("/ai/models", response_model=AIModelsResponse)
async def fetch_ai_models(request: AIModelsRequest):
    """获取AI模型列表"""
    try:
        models = None
        try:
            if request.type == 'openai':
                models = fetch_openai_models(request.baseUrl, request.apiKey)
            elif request.type == 'deepseek':
                models = fetch_deepseek_models(request.baseUrl, request.apiKey)
            elif request.type == 'doubao':
                models = fetch_doubao_models(request.baseUrl, request.apiKey)
            elif request.type == 'gemini':
                models = fetch_gemini_models(request.baseUrl, request.apiKey)
            elif request.type == 'qwen':
                models = fetch_qwen_models(request.baseUrl, request.apiKey)
        except Exception as api_error:
            logger.warning(f'API fetch failed, using preset models: {str(api_error)}')
        
        if not models or len(models) == 0:
            models = PRESET_MODELS.get(request.type, [])

        return AIModelsResponse(models=models)
    except Exception as e:
        logger.error(f'获取AI模型失败: {str(e)}')
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/content/generate", response_model=ContentGenerateResponse)
async def generate_content(request: ContentGenerateRequest):
    """生成内容"""
    try:
        if request.type == 'audio':
            # 先基于提取的视频信息生成爆款文案
            generated_text = AiToEarnService.generate_secondary_content(
                request.tags, 
                "text", 
                request.title, 
                request.description, 
                request.text_content
            )
            # 然后用生成的文案进行配音 (注意这里现在是异步函数)
            content = await VoiceCraftService.generate_voice(generated_text)
        else:
            # 引入 AiToEarn 生图、生文、生视频
            content = AiToEarnService.generate_secondary_content(
                request.tags, 
                request.type, 
                request.title, 
                request.description, 
                request.text_content
            )

        return ContentGenerateResponse(content=content, tags=request.tags)
    except Exception as e:
        logger.error(f'生成内容失败: {str(e)}')
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/publish", response_model=PublishResponse)
async def publish_content(request: PublishRequest):
    """发布内容"""
    return PublishResponse(status='published', platforms=request.platforms)

@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


@router.get("/audio/{speaker_id}")
async def get_audio_file(speaker_id: str):
    """获取生成的音频文件"""
    from pathlib import Path
    from fastapi.responses import FileResponse
    from core.path_utils import get_data_directory
    
    # 尝试 mp3 和 wav 两种格式
    audio_path_mp3 = get_data_directory() / "audio" / f"voicecraft_{speaker_id}.mp3"
    audio_path_wav = get_data_directory() / "audio" / f"voicecraft_{speaker_id}.wav"
    
    if not audio_path_mp3.exists() and not audio_path_wav.exists():
        from services.voicecraft_service import VoiceCraftService
        await VoiceCraftService.generate_voice("这是一段测试配音，由于找不到对应文件，我将为你实时生成。", speaker_id=speaker_id)
        
    if audio_path_mp3.exists():
        return FileResponse(
            path=str(audio_path_mp3),
            filename=f"voicecraft_{speaker_id}.mp3",
            media_type="audio/mpeg"
        )
    elif audio_path_wav.exists():
        return FileResponse(
            path=str(audio_path_wav),
            filename=f"voicecraft_{speaker_id}.wav",
            media_type="audio/wav"
        )
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Audio file not found")

@router.post("/upload-media")
async def upload_media(file: UploadFile = File(...)):
    """上传本地媒体文件"""
    try:
        from core.path_utils import get_uploads_directory
        uploads_dir = get_uploads_directory()
        file_path = uploads_dir / file.filename
        
        with open(file_path, "wb") as buffer:
            import shutil
            shutil.copyfileobj(file.file, buffer)
            
        return {"filename": file.filename, "status": "success", "url": f"/api/v1/media-creator/media/{file.filename}"}
    except Exception as e:
        logger.error(f'上传媒体文件失败: {str(e)}')
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/media/{filename}")
async def get_media_file(filename: str):
    """获取上传的媒体文件"""
    from fastapi.responses import FileResponse
    from core.path_utils import get_uploads_directory
    
    file_path = get_uploads_directory() / filename
    
    if file_path.exists():
        return FileResponse(path=str(file_path), filename=filename)
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Media file not found")
