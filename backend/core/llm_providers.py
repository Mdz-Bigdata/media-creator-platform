"""
多模型提供商统一接口
支持OpenAI、Gemini、硅基流动、阿里DashScope等
"""
import json
import logging
import os
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union
from enum import Enum
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

class ProviderType(Enum):
    """模型提供商类型"""
    DASHSCOPE = "dashscope"  # 阿里通义千问
    OPENAI = "openai"        # OpenAI
    GEMINI = "gemini"        # Google Gemini
    SILICONFLOW = "siliconflow"  # 硅基流动
    DEEPSEEK = "deepseek"    # DeepSeek
    VOLCENGINE = "volcengine" # 火山引擎
    DOUBAO = "doubao"        # 豆包
    NANO_BANANA = "nano_banana" # Nano Banana
    QWEN = "qwen"            # 通义千问（完整）

@dataclass
class ModelInfo:
    """模型信息"""
    name: str
    display_name: str
    provider: ProviderType
    max_tokens: int
    cost_per_token: Optional[float] = None
    description: Optional[str] = None

@dataclass
class LLMResponse:
    """LLM响应"""
    content: str
    usage: Optional[Dict[str, Any]] = None
    model: Optional[str] = None
    finish_reason: Optional[str] = None

class LLMProvider(ABC):
    """LLM提供商抽象基类"""
    
    def __init__(self, api_key: str, model_name: str, **kwargs):
        self.api_key = api_key
        self.model_name = model_name
        self.kwargs = kwargs
    
    @abstractmethod
    def call(self, prompt: str, input_data: Any = None, **kwargs) -> LLMResponse:
        """
        调用模型API
        
        Args:
            prompt: 提示词
            input_data: 输入数据
            **kwargs: 其他参数
            
        Returns:
            LLMResponse: 模型响应
        """
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """
        测试API连接
        
        Returns:
            bool: 连接是否成功
        """
        pass
    
    @abstractmethod
    def get_available_models(self) -> List[ModelInfo]:
        """
        获取可用模型列表
        
        Returns:
            List[ModelInfo]: 可用模型列表
        """
        pass
    
    def _build_full_input(self, prompt: str, input_data: Any = None) -> str:
        """构建完整的输入"""
        if input_data:
            if isinstance(input_data, dict):
                return f"{prompt}\n\n输入内容：\n{json.dumps(input_data, ensure_ascii=False, indent=2)}"
            else:
                return f"{prompt}\n\n输入内容：\n{input_data}"
        return prompt

class DashScopeProvider(LLMProvider):
    """阿里DashScope提供商"""
    
    def __init__(self, api_key: str, model_name: str = "qwen-plus", **kwargs):
        super().__init__(api_key, model_name, **kwargs)
        try:
            from dashscope import Generation
            self.generation = Generation
        except ImportError:
            raise ImportError("请安装dashscope: pip install dashscope")
    
    def call(self, prompt: str, input_data: Any = None, **kwargs) -> LLMResponse:
        """调用DashScope API"""
        try:
            full_input = self._build_full_input(prompt, input_data)
            
            response_or_gen = self.generation.call(
                model=self.model_name,
                prompt=full_input,
                api_key=self.api_key,
                stream=False,
                **kwargs
            )
            
            # 处理响应
            # DashScope的GenerationResponse虽然有__iter__方法，但不是真正的迭代器
            # 直接使用响应对象本身
            response = response_or_gen
            
            if response and response.status_code == 200:
                if response.output and response.output.text is not None:
                    return LLMResponse(
                        content=response.output.text,
                        model=self.model_name,
                        finish_reason=getattr(response.output, 'finish_reason', None)
                    )
                else:
                    finish_reason = getattr(response.output, 'finish_reason', 'unknown') if response.output else 'unknown'
                    logger.warning(f"API请求成功，但输出为空。结束原因: {finish_reason}")
                    return LLMResponse(content="")
            else:
                code = getattr(response, 'code', 'N/A')
                message = getattr(response, 'message', '未知API错误')
                raise Exception(f"API调用失败 - Status: {response.status_code}, Code: {code}, Message: {message}")
                
        except Exception as e:
            logger.error(f"DashScope调用失败: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """测试DashScope连接"""
        try:
            response = self.call("请回复'测试成功'")
            return "测试成功" in response.content or "success" in response.content.lower()
        except Exception as e:
            logger.error(f"DashScope连接测试失败: {e}")
            return False
    
    def fetch_models_dynamically(self) -> List[ModelInfo]:
        """动态获取DashScope模型列表 - 使用预设模型更可靠"""
        logger.info("DashScope using preset models for reliability")
        return self.get_available_models()
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取DashScope可用模型"""
        return [
            ModelInfo(
                name="qwen-plus",
                display_name="通义千问Plus",
                provider=ProviderType.DASHSCOPE,
                max_tokens=32768,
                description="阿里云通义千问Plus模型"
            ),
            ModelInfo(
                name="qwen-max",
                display_name="通义千问Max",
                provider=ProviderType.DASHSCOPE,
                max_tokens=8192,
                description="阿里云通义千问Max模型"
            ),
            ModelInfo(
                name="qwen-turbo",
                display_name="通义千问Turbo",
                provider=ProviderType.DASHSCOPE,
                max_tokens=8192,
                description="阿里云通义千问Turbo模型"
            )
        ]

class OpenAIProvider(LLMProvider):
    """OpenAI提供商"""
    
    def __init__(self, api_key: str, model_name: str = "gpt-3.5-turbo", base_url: Optional[str] = None, **kwargs):
        super().__init__(api_key, model_name, **kwargs)
        self.base_url = base_url
        try:
            import openai
            client_kwargs = {"api_key": api_key}
            if base_url:
                client_kwargs["base_url"] = base_url
            self.client = openai.OpenAI(**client_kwargs)
        except ImportError:
            raise ImportError("请安装openai: pip install openai")
    
    def call(self, prompt: str, input_data: Any = None, **kwargs) -> LLMResponse:
        """调用OpenAI API"""
        try:
            full_input = self._build_full_input(prompt, input_data)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": full_input}],
                **kwargs
            )
            
            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            } if response.usage else None
            
            return LLMResponse(
                content=content,
                usage=usage,
                model=self.model_name,
                finish_reason=response.choices[0].finish_reason
            )
            
        except Exception as e:
            logger.error(f"OpenAI调用失败: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """测试OpenAI连接"""
        try:
            response = self.call("请回复'测试成功'")
            return "测试成功" in response.content or "success" in response.content.lower()
        except Exception as e:
            logger.error(f"OpenAI连接测试失败: {e}")
            return False
            
    def fetch_models_dynamically(self) -> List[ModelInfo]:
        """动态获取模型列表"""
        try:
            models = self.client.models.list()
            return [
                ModelInfo(
                    name=model.id,
                    display_name=model.id,
                    provider=ProviderType.OPENAI, # generic
                    max_tokens=8192,
                    description=f"Model {model.id}"
                ) for model in models.data
            ]
        except Exception as e:
            logger.error(f"Failed to fetch models: {e}")
            return self.get_available_models()
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取OpenAI可用模型"""
        return [
            ModelInfo(
                name="gpt-3.5-turbo",
                display_name="GPT-3.5 Turbo",
                provider=ProviderType.OPENAI,
                max_tokens=4096,
                description="OpenAI GPT-3.5 Turbo模型"
            ),
            ModelInfo(
                name="gpt-4",
                display_name="GPT-4",
                provider=ProviderType.OPENAI,
                max_tokens=8192,
                description="OpenAI GPT-4模型"
            ),
            ModelInfo(
                name="gpt-4-turbo",
                display_name="GPT-4 Turbo",
                provider=ProviderType.OPENAI,
                max_tokens=128000,
                description="OpenAI GPT-4 Turbo模型"
            )
        ]

class GeminiProvider(LLMProvider):
    """Google Gemini提供商"""
    
    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash", **kwargs):
        super().__init__(api_key, model_name, **kwargs)
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
        except ImportError:
            raise ImportError("请安装google-generativeai: pip install google-generativeai")
    
    def call(self, prompt: str, input_data: Any = None, **kwargs) -> LLMResponse:
        """调用Gemini API"""
        try:
            full_input = self._build_full_input(prompt, input_data)
            
            response = self.model.generate_content(full_input, **kwargs)
            
            return LLMResponse(
                content=response.text,
                model=self.model_name,
                finish_reason=getattr(response, 'finish_reason', None)
            )
            
        except Exception as e:
            logger.error(f"Gemini调用失败: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """测试Gemini连接"""
        try:
            response = self.call("请回复'测试成功'")
            return "测试成功" in response.content or "success" in response.content.lower()
        except Exception as e:
            logger.error(f"Gemini连接测试失败: {e}")
            return False
    
    def fetch_models_dynamically(self) -> List[ModelInfo]:
        """动态获取Gemini模型列表 - 使用预设模型更可靠"""
        logger.info("Gemini using preset models for reliability")
        return self.get_available_models()
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取Gemini可用模型"""
        return [
            ModelInfo(
                name="gemini-3.1-pro",
                display_name="Gemini 3.1 Pro",
                provider=ProviderType.GEMINI,
                max_tokens=2000000,
                description="最强多模态模型"
            ),
            ModelInfo(
                name="gemini-3-flash",
                display_name="Gemini 3 Flash",
                provider=ProviderType.GEMINI,
                max_tokens=1000000,
                description="极速多模态模型"
            ),
            ModelInfo(
                name="gemini-2.0-flash-exp",
                display_name="Gemini 2.0 Flash Exp",
                provider=ProviderType.GEMINI,
                max_tokens=1000000,
                description="实验性快速模型"
            ),
            ModelInfo(
                name="gemini-pro",
                display_name="Gemini Pro",
                provider=ProviderType.GEMINI,
                max_tokens=8192,
                description="基础多模态模型"
            ),
            ModelInfo(
                name="gemini-pro-vision",
                display_name="Gemini Pro Vision",
                provider=ProviderType.GEMINI,
                max_tokens=8192,
                description="视觉理解模型"
            )
        ]

class SiliconFlowProvider(LLMProvider):
    """硅基流动提供商"""
    
    def __init__(self, api_key: str, model_name: str = "Qwen/Qwen2.5-7B-Instruct", **kwargs):
        super().__init__(api_key, model_name, **kwargs)
        self.base_url = "https://api.siliconflow.cn/v1"
    
    def call(self, prompt: str, input_data: Any = None, **kwargs) -> LLMResponse:
        """调用硅基流动API"""
        try:
            import requests
            
            full_input = self._build_full_input(prompt, input_data)
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": full_input}],
                "stream": False,
                **kwargs
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            content = result["choices"][0]["message"]["content"]
            usage = result.get("usage")
            
            return LLMResponse(
                content=content,
                usage=usage,
                model=self.model_name,
                finish_reason=result["choices"][0].get("finish_reason")
            )
            
        except Exception as e:
            logger.error(f"硅基流动调用失败: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """测试硅基流动连接"""
        try:
            response = self.call("请回复'测试成功'")
            return "测试成功" in response.content or "success" in response.content.lower()
        except Exception as e:
            logger.error(f"硅基流动连接测试失败: {e}")
            return False
    
    def fetch_models_dynamically(self) -> List[ModelInfo]:
        """动态获取硅基流动模型列表"""
        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(
                f"{self.base_url}/models",
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            models = []
            for model in data.get("data", []):
                model_id = model.get("id", "")
                max_tokens = model.get("context_length", 32768)
                
                models.append(ModelInfo(
                    name=model_id,
                    display_name=model_id,
                    provider=ProviderType.SILICONFLOW,
                    max_tokens=max_tokens,
                    description=f"硅基流动模型 {model_id}"
                ))
            
            return models if models else self.get_available_models()
        except Exception as e:
            logger.error(f"Failed to fetch SiliconFlow models: {e}")
            return self.get_available_models()
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取硅基流动可用模型"""
        return [
            ModelInfo(
                name="Qwen/Qwen2.5-7B-Instruct",
                display_name="Qwen2.5-7B",
                provider=ProviderType.SILICONFLOW,
                max_tokens=32768,
                description="硅基流动Qwen2.5-7B模型"
            ),
            ModelInfo(
                name="Qwen/Qwen2.5-14B-Instruct",
                display_name="Qwen2.5-14B",
                provider=ProviderType.SILICONFLOW,
                max_tokens=32768,
                description="硅基流动Qwen2.5-14B模型"
            ),
            ModelInfo(
                name="Qwen/Qwen2.5-32B-Instruct",
                display_name="Qwen2.5-32B",
                provider=ProviderType.SILICONFLOW,
                max_tokens=32768,
                description="硅基流动Qwen2.5-32B模型"
            ),
            ModelInfo(
                name="deepseek-ai/DeepSeek-V2.5",
                display_name="DeepSeek-V2.5",
                provider=ProviderType.SILICONFLOW,
                max_tokens=65536,
                description="硅基流动DeepSeek-V2.5模型"
            )
        ]

class DeepSeekProvider(OpenAIProvider):
    """DeepSeek提供商"""
    
    def __init__(self, api_key: str, model_name: str = "deepseek-chat", base_url: Optional[str] = None, **kwargs):
        if not base_url:
            base_url = "https://api.deepseek.com/v1"
        super().__init__(api_key, model_name, base_url=base_url, **kwargs)
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取DeepSeek可用模型"""
        return [
            ModelInfo(
                name="deepseek-chat",
                display_name="DeepSeek Chat",
                provider=ProviderType.DEEPSEEK,
                max_tokens=65536,
                description="通用对话模型"
            ),
            ModelInfo(
                name="deepseek-reasoner",
                display_name="DeepSeek Reasoner",
                provider=ProviderType.DEEPSEEK,
                max_tokens=65536,
                description="代码生成模型"
            )
        ]

class DoubaoProvider(OpenAIProvider):
    """豆包提供商"""
    
    def __init__(self, api_key: str, model_name: str = "doubao-seedance-2-0-260128", base_url: Optional[str] = None, **kwargs):
        if not base_url:
            base_url = "https://ark.cn-beijing.volces.com/api/v3"
        super().__init__(api_key, model_name, base_url=base_url, **kwargs)
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取豆包可用模型"""
        return [
            ModelInfo(
                name="doubao-seed-2-0-pro-260215",
                display_name="Doubao-Seed-2.0-pro",
                provider=ProviderType.DOUBAO,
                max_tokens=32768,
                description="推理模型"
            ),
            ModelInfo(
                name="doubao-seed-2-0-code-preview-260215",
                display_name="Doubao-Seed-2.0-Code",
                provider=ProviderType.DOUBAO,
                max_tokens=32768,
                description="推理模型"
            ),
            ModelInfo(
                name="doubao-1-5-pro-32k-250115",
                display_name="Doubao-1.5-pro-32k",
                provider=ProviderType.DOUBAO,
                max_tokens=32768,
                description="轻量对话长文本模型"
            ),
            ModelInfo(
                name="doubao-seedance-2-0-260128",
                display_name="Doubao-Seedance-2.0",
                provider=ProviderType.DOUBAO,
                max_tokens=32768,
                description="多模态模型"
            ),
            ModelInfo(
                name="doubao-seedream-5-0-260128",
                display_name="Doubao-Seedream-5.0-lite",
                provider=ProviderType.DOUBAO,
                max_tokens=4096,
                description="图像模型"
            )
        ]

class NanoBananaProvider(LLMProvider):
    """Nano Banana提供商"""
    
    def __init__(self, api_key: str, model_name: str = "nano-banana-pro", **kwargs):
        super().__init__(api_key, model_name, **kwargs)
        self.base_url = kwargs.get("base_url", "https://api.nanobanana.ai/v1")
    
    def call(self, prompt: str, input_data: Any = None, **kwargs) -> LLMResponse:
        """调用Nano Banana API"""
        try:
            import requests
            
            full_input = self._build_full_input(prompt, input_data)
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model_name,
                "prompt": full_input,
                **kwargs
            }
            
            response = requests.post(
                f"{self.base_url}/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            content = result.get("choices", [{}])[0].get("text", "")
            
            return LLMResponse(
                content=content,
                model=self.model_name,
                finish_reason=result.get("finish_reason")
            )
            
        except Exception as e:
            logger.error(f"Nano Banana调用失败: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """测试Nano Banana连接"""
        try:
            response = self.call("请回复'测试成功'")
            return "测试成功" in response.content or "success" in response.content.lower()
        except Exception as e:
            logger.error(f"Nano Banana连接测试失败: {e}")
            return False
    
    def fetch_models_dynamically(self) -> List[ModelInfo]:
        """动态获取Nano Banana模型列表"""
        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(
                f"{self.base_url}/models",
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            models = []
            for model in data.get("data", []):
                model_id = model.get("id", "")
                max_tokens = model.get("max_tokens", 4096)
                
                models.append(ModelInfo(
                    name=model_id,
                    display_name=model_id,
                    provider=ProviderType.NANO_BANANA,
                    max_tokens=max_tokens,
                    description=f"Nano Banana模型 {model_id}"
                ))
            
            return models if models else self.get_available_models()
        except Exception as e:
            logger.error(f"Failed to fetch Nano Banana models: {e}")
            return self.get_available_models()
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取Nano Banana可用模型"""
        return [
            ModelInfo(
                name="nano-banana-pro",
                display_name="Nano Banana Pro",
                provider=ProviderType.NANO_BANANA,
                max_tokens=4096,
                description="图像生成模型"
            )
        ]

class QwenProvider(DashScopeProvider):
    """通义千问（完整）提供商"""
    
    def get_available_models(self) -> List[ModelInfo]:
        """获取通义千问完整模型列表"""
        return [
            ModelInfo(
                name="qwen3.5-plus",
                display_name="Qwen 3.5 Plus",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="高质量对话模型"
            ),
            ModelInfo(
                name="qwen3-coder-plus",
                display_name="Qwen 3 Coder Plus",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="高级代码生成模型"
            ),
            ModelInfo(
                name="qwen3-coder-next",
                display_name="Qwen 3 Coder Next",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="下一代代码模型"
            ),
            ModelInfo(
                name="qwen3-max-2026-01-23",
                display_name="Qwen 3 Max (2026-01-23)",
                provider=ProviderType.QWEN,
                max_tokens=8192,
                description="最新旗舰版对话模型"
            ),
            ModelInfo(
                name="qwen-image-2.0-pro",
                display_name="Qwen Image 2.0 Pro",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="专业图像生成模型"
            )
        ]

class LLMProviderFactory:
    """LLM提供商工厂"""
    
    _providers = {
        ProviderType.QWEN: QwenProvider,
        ProviderType.OPENAI: OpenAIProvider,
        ProviderType.GEMINI: GeminiProvider,
        ProviderType.SILICONFLOW: SiliconFlowProvider,
        ProviderType.DEEPSEEK: DeepSeekProvider,
        ProviderType.VOLCENGINE: OpenAIProvider,
        ProviderType.DOUBAO: DoubaoProvider,
        ProviderType.NANO_BANANA: NanoBananaProvider,
    }
    
    @classmethod
    def create_provider(cls, provider_type: ProviderType, api_key: str, model_name: str, base_url: Optional[str] = None, **kwargs) -> LLMProvider:
        """创建提供商实例"""
        if provider_type not in cls._providers:
            raise ValueError(f"不支持的提供商类型: {provider_type}")
        
        provider_class = cls._providers[provider_type]
        if provider_type in [ProviderType.OPENAI, ProviderType.DEEPSEEK, ProviderType.VOLCENGINE, ProviderType.DOUBAO]:
            return provider_class(api_key=api_key, model_name=model_name, base_url=base_url, **kwargs)
        elif provider_type == ProviderType.NANO_BANANA:
            return provider_class(api_key=api_key, model_name=model_name, base_url=base_url, **kwargs)
        return provider_class(api_key, model_name, **kwargs)
    
    @classmethod
    def get_all_available_models(cls) -> Dict[ProviderType, List[ModelInfo]]:
        """获取所有提供商的可用模型 - 使用静态预设"""
        models = {}
        
        # Qwen
        models[ProviderType.QWEN] = [
            ModelInfo(
                name="qwen3.5-plus",
                display_name="Qwen 3.5 Plus",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="高质量对话模型"
            ),
            ModelInfo(
                name="qwen3-coder-plus",
                display_name="Qwen 3 Coder Plus",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="高级代码生成模型"
            ),
            ModelInfo(
                name="qwen3-coder-next",
                display_name="Qwen 3 Coder Next",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="下一代代码模型"
            ),
            ModelInfo(
                name="qwen3-max-2026-01-23",
                display_name="Qwen 3 Max (2026-01-23)",
                provider=ProviderType.QWEN,
                max_tokens=8192,
                description="最新旗舰版对话模型"
            ),
            ModelInfo(
                name="wan2.6-t2v",
                display_name="Wan 2.6 T2V",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="文本生成视频模型"
            ),
            ModelInfo(
                name="wan2.5-t2v-preview",
                display_name="Wan 2.5 T2V Preview",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="文本生成视频预览版"
            ),
            ModelInfo(
                name="wan2.6-i2v-flash",
                display_name="Wan 2.6 I2V Flash",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="极速图像生成视频模型"
            ),
            ModelInfo(
                name="wan2.6-i2v",
                display_name="Wan 2.6 I2V",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="图像生成视频模型"
            ),
            ModelInfo(
                name="wan2.6-r2v",
                display_name="Wan 2.6 R2V",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="视频重绘模型"
            ),
            ModelInfo(
                name="wan2.2-s2v",
                display_name="Wan 2.2 S2V",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="分镜头生成视频模型"
            ),
            ModelInfo(
                name="wan2.2-animate-move",
                display_name="Wan 2.2 Animate Move",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="视频运镜控制模型"
            ),
            ModelInfo(
                name="wan2.2-animate-mix",
                display_name="Wan 2.2 Animate Mix",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="视频混合动画模型"
            ),
            ModelInfo(
                name="animate-anyone-gen2",
                display_name="Animate Anyone Gen2",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="人物动作生成视频"
            ),
            ModelInfo(
                name="videoretalk",
                display_name="Video Retalk",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="视频口型同步模型"
            ),
            ModelInfo(
                name="pixverse/pixverse-v5.6-t2v",
                display_name="Pixverse v5.6 T2V",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="Pixverse文本生成视频"
            ),
            ModelInfo(
                name="fun-asr-realtime",
                display_name="Fun ASR Realtime",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="实时语音识别"
            ),
            ModelInfo(
                name="fun-asr-realtime-2026-02-28",
                display_name="Fun ASR Realtime 0228",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="实时语音识别版本"
            ),
            ModelInfo(
                name="fun-asr-realtime-2025-11-07",
                display_name="Fun ASR Realtime 1107",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="实时语音识别版本"
            ),
            ModelInfo(
                name="qwen-image-2.0-pro",
                display_name="Qwen Image 2.0 Pro",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="专业图像生成模型"
            ),
            ModelInfo(
                name="qwen3-vl-embedding",
                display_name="Qwen 3 VL Embedding",
                provider=ProviderType.QWEN,
                max_tokens=4096,
                description="视觉及多模态向量化模型"
            ),
            ModelInfo(
                name="qwen3-omni-flash-realtime",
                display_name="Qwen 3 Omni Flash Realtime",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="全模态实时快语言模型"
            ),
            ModelInfo(
                name="qwen3-omni-flash",
                display_name="Qwen 3 Omni Flash",
                provider=ProviderType.QWEN,
                max_tokens=32768,
                description="全模态快语言模型"
            )
        ]
        
        # OpenAI
        models[ProviderType.OPENAI] = [
            ModelInfo(
                name="gpt-3.5-turbo",
                display_name="GPT-3.5 Turbo",
                provider=ProviderType.OPENAI,
                max_tokens=4096,
                description="OpenAI GPT-3.5 Turbo模型"
            ),
            ModelInfo(
                name="gpt-4",
                display_name="GPT-4",
                provider=ProviderType.OPENAI,
                max_tokens=8192,
                description="OpenAI GPT-4模型"
            ),
            ModelInfo(
                name="gpt-4-turbo",
                display_name="GPT-4 Turbo",
                provider=ProviderType.OPENAI,
                max_tokens=128000,
                description="OpenAI GPT-4 Turbo模型"
            )
        ]
        
        # Gemini
        models[ProviderType.GEMINI] = [
            ModelInfo(
                name="gemini-3.1-pro",
                display_name="Gemini 3.1 Pro",
                provider=ProviderType.GEMINI,
                max_tokens=2000000,
                description="最强多模态模型"
            ),
            ModelInfo(
                name="gemini-3-flash",
                display_name="Gemini 3 Flash",
                provider=ProviderType.GEMINI,
                max_tokens=1000000,
                description="极速多模态模型"
            ),
            ModelInfo(
                name="gemini-2.0-flash-exp",
                display_name="Gemini 2.0 Flash Exp",
                provider=ProviderType.GEMINI,
                max_tokens=1000000,
                description="实验性快速模型"
            ),
            ModelInfo(
                name="gemini-pro",
                display_name="Gemini Pro",
                provider=ProviderType.GEMINI,
                max_tokens=8192,
                description="基础多模态模型"
            ),
            ModelInfo(
                name="gemini-pro-vision",
                display_name="Gemini Pro Vision",
                provider=ProviderType.GEMINI,
                max_tokens=8192,
                description="视觉理解模型"
            )
        ]
        
        # SiliconFlow
        models[ProviderType.SILICONFLOW] = [
            ModelInfo(
                name="Qwen/Qwen2.5-7B-Instruct",
                display_name="Qwen2.5-7B",
                provider=ProviderType.SILICONFLOW,
                max_tokens=32768,
                description="硅基流动Qwen2.5-7B模型"
            ),
            ModelInfo(
                name="Qwen/Qwen2.5-14B-Instruct",
                display_name="Qwen2.5-14B",
                provider=ProviderType.SILICONFLOW,
                max_tokens=32768,
                description="硅基流动Qwen2.5-14B模型"
            ),
            ModelInfo(
                name="deepseek-ai/DeepSeek-V2.5",
                display_name="DeepSeek-V2.5",
                provider=ProviderType.SILICONFLOW,
                max_tokens=65536,
                description="硅基流动DeepSeek-V2.5模型"
            )
        ]
        
        # DeepSeek
        models[ProviderType.DEEPSEEK] = [
            ModelInfo(
                name="deepseek-chat",
                display_name="DeepSeek Chat",
                provider=ProviderType.DEEPSEEK,
                max_tokens=65536,
                description="通用对话模型"
            ),
            ModelInfo(
                name="deepseek-reasoner",
                display_name="DeepSeek Reasoner",
                provider=ProviderType.DEEPSEEK,
                max_tokens=65536,
                description="代码生成模型"
            )
        ]
        
        # Doubao
        models[ProviderType.DOUBAO] = [
            ModelInfo(
                name="doubao-seed-2-0-pro-260215",
                display_name="Doubao-Seed-2.0-pro",
                provider=ProviderType.DOUBAO,
                max_tokens=32768,
                description="推理模型"
            ),
            ModelInfo(
                name="doubao-seedance-2-0-260128",
                display_name="Doubao-Seedance-2.0",
                provider=ProviderType.DOUBAO,
                max_tokens=32768,
                description="多模态模型"
            ),
            ModelInfo(
                name="doubao-seedream-5-0-260128",
                display_name="Doubao-Seedream-5.0-lite",
                provider=ProviderType.DOUBAO,
                max_tokens=4096,
                description="图像模型"
            )
        ]
        
        # Nano Banana
        models[ProviderType.NANO_BANANA] = [
            ModelInfo(
                name="nano-banana-pro",
                display_name="Nano Banana Pro",
                provider=ProviderType.NANO_BANANA,
                max_tokens=4096,
                description="图像生成模型"
            )
        ]
        
        # VolcEngine
        models[ProviderType.VOLCENGINE] = [
            ModelInfo(
                name="doubao-pro-32k",
                display_name="Doubao Pro 32K",
                provider=ProviderType.VOLCENGINE,
                max_tokens=32768,
                description="火山引擎豆包模型"
            )
        ]
        
        return models
