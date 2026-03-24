import express from 'express';
import axios from 'axios';
import { AIProvider } from '../models/aiProvider.js';

const router = express.Router();

// 获取所有AI供应商
router.get('/', async (req, res) => {
  try {
    const providers = await AIProvider.find();
    res.json(providers);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// 仅获取模型列表（不保存）
router.post('/fetch-models', async (req, res) => {
  try {
    const { type, baseUrl, apiKey } = req.body;

    const response = await axios.post('http://python-services:5000/ai/models', {
      type,
      baseUrl,
      apiKey
    });

    res.json({ models: response.data.models });
  } catch (error) {
    res.status(500).json({ error: error.response?.data?.error || error.message });
  }
});

// 添加AI供应商
router.post('/', async (req, res) => {
  try {
    const { name, type, baseUrl, apiKey, selectedModels } = req.body;

    // 先获取所有可用模型
    const response = await axios.post('http://python-services:5000/ai/models', {
      type,
      baseUrl,
      apiKey
    });

    const allModels = response.data.models || [];
    
    // 筛选出用户选择的模型
    const selectedModelObjects = allModels.filter(model => 
      selectedModels.includes(model.id)
    );

    const provider = new AIProvider({
      name,
      type,
      baseUrl,
      apiKey,
      models: selectedModelObjects
    });

    await provider.save();
    res.json(provider);
  } catch (error) {
    res.status(500).json({ error: error.response?.data?.error || error.message });
  }
});

// 刷新模型列表
router.post('/:id/refresh', async (req, res) => {
  try {
    const provider = await AIProvider.findById(req.params.id);

    const response = await axios.post('http://python-services:5000/ai/models', {
      type: provider.type,
      baseUrl: provider.baseUrl,
      apiKey: provider.apiKey
    });

    provider.models = response.data.models;
    await provider.save();

    res.json(provider);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// 删除供应商
router.delete('/:id', async (req, res) => {
  try {
    await AIProvider.findByIdAndDelete(req.params.id);
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
