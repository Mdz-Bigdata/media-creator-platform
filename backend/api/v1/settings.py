"""
设置API路由
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import os
import json
from pathlib import Path

router = APIRouter()

class SettingsRequest(BaseModel):
    """设置请求模型"""
    # 多提供商支持
    llm_provider: Optional[str] = None
    dashscope_api_key: Optional[str] = None
    qwen_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    siliconflow_api_key: Optional[str] = None
    deepseek_api_key: Optional[str] = None
    doubao_api_key: Optional[str] = None
    nano_banana_api_key: Optional[str] = None
    volcengine_api_key: Optional[str] = None
    model_name: Optional[str] = None
    chunk_size: Optional[int] = None
    min_score_threshold: Optional[float] = None
    max_clips_per_collection: Optional[int] = None
    
    model_config = {
        "protected_namespaces": ()
    }

class ApiKeyTestRequest(BaseModel):
    """API密钥测试请求"""
    provider: str
    api_key: str
    model_name: str
    base_url: Optional[str] = None
    
    model_config = {
        "protected_namespaces": ()
    }

class ApiKeyTestResponse(BaseModel):
    """API密钥测试响应"""
    success: bool
    error: Optional[str] = None

class FetchModelsRequest(BaseModel):
    """获取可用模型请求"""
    provider: str
    api_key: str
    base_url: Optional[str] = None
    
    model_config = {
        "protected_namespaces": ()
    }

def get_settings_file_path() -> Path:
    """获取设置文件路径"""
    from core.path_utils import get_settings_file_path as get_settings_path
    return get_settings_path()

def load_settings() -> Dict[str, Any]:
    """加载设置 - 支持多供应商配置"""
    settings_file = get_settings_file_path()
    
    default_settings = {
        "llm_provider": "qwen",
        "dashscope_api_key": "",
        "qwen_api_key": "",
        "openai_api_key": "",
        "gemini_api_key": "",
        "siliconflow_api_key": "",
        "deepseek_api_key": "",
        "doubao_api_key": "",
        "nano_banana_api_key": "",
        "volcengine_api_key": "",
        "model_name": "qwen3.5-plus",
        "chunk_size": 5000,
        "min_score_threshold": 0.7,
        "max_clips_per_collection": 5,
        "providers": {}
    }
    
    if settings_file.exists():
        try:
            with open(settings_file, 'r', encoding='utf-8') as f:
                saved_settings = json.load(f)
                default_settings.update(saved_settings)
        except Exception as e:
            print(f"加载设置文件失败: {e}")
    
    return default_settings

def save_settings(settings: Dict[str, Any]):
    """保存设置"""
    settings_file = get_settings_file_path()
    settings_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(settings_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存设置失败: {e}")

@router.get("")
async def get_settings():
    """获取系统设置"""
    try:
        settings = load_settings()
        # 直接返回完整的设置，不隐藏API key
        return settings
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"加载设置失败: {e}")

@router.post("")
async def update_settings(request: SettingsRequest):
    """更新系统设置"""
    try:
        settings = load_settings()
        
        # 更新多提供商设置
        if request.llm_provider is not None:
            settings["llm_provider"] = request.llm_provider
        
        if request.dashscope_api_key is not None:
            settings["dashscope_api_key"] = request.dashscope_api_key
            # 同时设置环境变量（保持兼容性）
            os.environ["DASHSCOPE_API_KEY"] = request.dashscope_api_key
        
        if request.openai_api_key is not None:
            settings["openai_api_key"] = request.openai_api_key
        
        if request.gemini_api_key is not None:
            settings["gemini_api_key"] = request.gemini_api_key
        
        if request.siliconflow_api_key is not None:
            settings["siliconflow_api_key"] = request.siliconflow_api_key
        
        if request.qwen_api_key is not None:
            settings["qwen_api_key"] = request.qwen_api_key
        
        if request.deepseek_api_key is not None:
            settings["deepseek_api_key"] = request.deepseek_api_key
        
        if request.doubao_api_key is not None:
            settings["doubao_api_key"] = request.doubao_api_key
        
        if request.nano_banana_api_key is not None:
            settings["nano_banana_api_key"] = request.nano_banana_api_key
        
        if request.volcengine_api_key is not None:
            settings["volcengine_api_key"] = request.volcengine_api_key
        
        if request.model_name is not None:
            settings["model_name"] = request.model_name
        
        if request.chunk_size is not None:
            settings["chunk_size"] = request.chunk_size
        
        if request.min_score_threshold is not None:
            settings["min_score_threshold"] = request.min_score_threshold
        
        if request.max_clips_per_collection is not None:
            settings["max_clips_per_collection"] = request.max_clips_per_collection
        
        # 保存设置
        save_settings(settings)
        
        # 更新LLM管理器
        try:
            from core.llm_manager import get_llm_manager
            llm_manager = get_llm_manager()
            llm_manager.update_settings(settings)
        except Exception as e:
            print(f"更新LLM管理器失败: {e}")
        
        return {"message": "设置更新成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新设置失败: {e}")

@router.post("/test-api-key")
async def test_api_key(request: ApiKeyTestRequest) -> ApiKeyTestResponse:
    """测试API密钥"""
    try:
        # 导入LLM管理器
        from core.llm_manager import get_llm_manager
        from core.llm_providers import ProviderType
        
        # 验证提供商类型
        try:
            provider_type = ProviderType(request.provider)
        except ValueError:
            return ApiKeyTestResponse(success=False, error=f"不支持的提供商类型: {request.provider}")
        
        # 测试连接
        llm_manager = get_llm_manager()
        success = llm_manager.test_provider_connection(provider_type, request.api_key, request.model_name, request.base_url)
        
        if success:
            return ApiKeyTestResponse(success=True)
        else:
            return ApiKeyTestResponse(success=False, error="API连接测试失败")
                
    except Exception as e:
        return ApiKeyTestResponse(success=False, error=str(e))

@router.get("/available-models")
async def get_available_models():
    """获取所有可用模型"""
    try:
        from core.llm_manager import get_llm_manager
        llm_manager = get_llm_manager()
        return llm_manager.get_all_available_models()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取可用模型失败: {e}")

@router.post("/fetch-models")
async def fetch_models(request: FetchModelsRequest):
    """动态获取模型列表 - 使用静态预设"""
    try:
        from core.llm_providers import ProviderType, LLMProviderFactory
        
        try:
            provider_type = ProviderType(request.provider)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"不支持的提供商: {request.provider}")
        
        # 直接获取所有提供商的静态模型列表
        all_models = LLMProviderFactory.get_all_available_models()
        models = all_models.get(provider_type, [])
            
        return [
            {
                "name": model.name,
                "display_name": model.display_name,
                "max_tokens": model.max_tokens,
                "description": model.description
            }
            for model in models
        ]
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"获取模型列表失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取模型列表失败: {e}")

@router.get("/current-provider")
async def get_current_provider():
    """获取当前提供商信息"""
    try:
        from core.llm_manager import get_llm_manager
        llm_manager = get_llm_manager()
        return llm_manager.get_current_provider_info()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取当前提供商信息失败: {e}") 

class ProviderConfigRequest(BaseModel):
    """供应商配置请求"""
    provider: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    enabled: Optional[bool] = True
    
    model_config = {
        "protected_namespaces": ()
    }

@router.post("/provider-config")
async def save_provider_config(request: ProviderConfigRequest):
    """保存单个供应商配置"""
    try:
        settings = load_settings()
        
        if "providers" not in settings:
            settings["providers"] = {}
        
        provider_config = settings["providers"].get(request.provider, {})
        
        if request.api_key is not None:
            provider_config["api_key"] = request.api_key
        if request.base_url is not None:
            provider_config["base_url"] = request.base_url
        if request.model_name is not None:
            provider_config["model_name"] = request.model_name
        if request.enabled is not None:
            provider_config["enabled"] = request.enabled
        
        settings["providers"][request.provider] = provider_config
        
        save_settings(settings)
        
        try:
            from core.llm_manager import get_llm_manager
            llm_manager = get_llm_manager()
            llm_manager.update_settings(settings)
        except Exception as e:
            print(f"更新LLM管理器失败: {e}")
        
        return {"message": "供应商配置保存成功", "provider": request.provider}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存供应商配置失败: {e}")

@router.get("/provider-config/{provider}")
async def get_provider_config(provider: str):
    """获取单个供应商配置"""
    try:
        settings = load_settings()
        provider_config = settings.get("providers", {}).get(provider, {})
        return {"provider": provider, "config": provider_config}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取供应商配置失败: {e}")

@router.get("/provider-configs")
async def get_all_provider_configs():
    """获取所有供应商配置"""
    try:
        settings = load_settings()
        return {"providers": settings.get("providers", {})}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取供应商配置失败: {e}")

@router.delete("/provider-config/{provider}")
async def delete_provider_config(provider: str):
    """删除供应商配置"""
    try:
        settings = load_settings()
        
        if "providers" in settings and provider in settings["providers"]:
            del settings["providers"][provider]
            save_settings(settings)
            
            try:
                from core.llm_manager import get_llm_manager
                llm_manager = get_llm_manager()
                llm_manager.update_settings(settings)
            except Exception as e:
                print(f"更新LLM管理器失败: {e}")
        
        return {"message": "供应商配置删除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除供应商配置失败: {e}")