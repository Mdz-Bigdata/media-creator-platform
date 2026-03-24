import express from 'express';
import axios from 'axios';
import { Content, Video } from '../models/index.js';

const router = express.Router();

// Generate content from video
router.post('/generate', async (req, res) => {
  try {
    const { videoId, type, tags } = req.body;

    // Call Python AI service
    const response = await axios.post('http://python-services:5000/generate', {
      videoId,
      type,
      tags
    });

    const content = new Content({
      sourceVideoId: videoId,
      type,
      content: response.data.content,
      tags: response.data.tags || tags,
      aiGenerated: true
    });

    await content.save();
    res.json(content);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get all content
router.get('/', async (req, res) => {
  try {
    const content = await Content.find().populate('sourceVideoId').sort({ createdAt: -1 });
    res.json(content);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// AI text actions (expand, summarize, rewrite)
router.post('/ai-action', async (req, res) => {
  try {
    const { action, text, providerId } = req.body;
    
    // 本地简单处理函数（备选方案）
    const localProcess = (action, text) => {
      switch(action) {
        case 'expand':
          return `${text}\n\n（这是本地扩写版本，建议配置AI供应商获取更好的效果）`;
        case 'summarize':
          return text.substring(0, 100) + '...';
        case 'rewrite':
          return `【改写版本】${text}`;
        default:
          return text;
      }
    };

    if (!providerId) {
      return res.json({ result: localProcess(action, text) });
    }

    try {
      const { AIProvider } = await import('../models/aiProvider.js');
      const provider = await AIProvider.findById(providerId);

      if (!provider || !provider.models || provider.models.length === 0) {
        return res.json({ result: localProcess(action, text) });
      }

      const prompts = {
        expand: `请扩写以下内容，使其更加详细和丰富：\n\n${text}`,
        summarize: `请总结以下内容，提取核心要点：\n\n${text}`,
        rewrite: `请改写以下内容，保持原意但使用不同的表达方式：\n\n${text}`
      };

      const response = await axios.post(`${provider.baseUrl}/v1/chat/completions`, {
        model: provider.models[0]?.id || 'default',
        messages: [{ role: 'user', content: prompts[action] }]
      }, {
        headers: { 'Authorization': `Bearer ${provider.apiKey}` },
        timeout: 15000
      });

      res.json({ result: response.data.choices[0].message.content });
    } catch (aiError) {
      console.log('AI操作失败，使用本地处理:', aiError.message);
      res.json({ result: localProcess(action, text) });
    }
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Generate tags
router.post('/generate-tags', async (req, res) => {
  try {
    const { title, content, providerId } = req.body;
    
    // 本地标签生成函数（备选方案）
    const generateLocalTags = (title, content) => {
      const text = `${title} ${content}`.toLowerCase();
      const keywords = [
        '教程', '搞笑', '美食', '旅游', '科技', '音乐', '游戏', '美妆', 
        '健身', '宠物', 'vlog', '日常', '分享', '推荐', '评测', '开箱',
        '学习', '工作', '生活', '技巧', '干货', '知识', '科普', '资讯',
        '电影', '电视剧', '综艺', '动漫', '小说', '书籍', '阅读',
        '穿搭', '时尚', '护肤', '化妆', '美甲', '发型',
        '烹饪', '烘焙', '甜点', '家常菜', '外卖', '探店',
        '旅行', '自驾', '徒步', '露营', '风景', '城市',
        '编程', '代码', '开发', '设计', 'UI', 'UX', '产品',
        '数码', '手机', '电脑', '平板', '耳机', '音响',
        '运动', '瑜伽', '跑步', '健身', '篮球', '足球',
        '萌宠', '猫咪', '狗狗', '兔子', '仓鼠', '水族'
      ];
      
      const foundTags = keywords.filter(k => text.includes(k));
      return foundTags.slice(0, 8);
    };

    // 如果没有providerId，直接使用本地生成
    if (!providerId) {
      const tags = generateLocalTags(title, content);
      return res.json({ tags });
    }

    try {
      const { AIProvider } = await import('../models/aiProvider.js');
      const provider = await AIProvider.findById(providerId);

      if (!provider || !provider.models || provider.models.length === 0) {
        const tags = generateLocalTags(title, content);
        return res.json({ tags });
      }

      const prompt = `请为以下内容生成5-10个相关标签，只返回标签列表，用逗号分隔：\n\n标题：${title}\n内容：${content}`;

      const response = await axios.post(`${provider.baseUrl}/v1/chat/completions`, {
        model: provider.models[0]?.id || 'default',
        messages: [{ role: 'user', content: prompt }]
      }, {
        headers: { 'Authorization': `Bearer ${provider.apiKey}` },
        timeout: 10000
      });

      const tagsText = response.data.choices[0].message.content;
      const tags = tagsText.split(/[,，、]/).map(t => t.trim()).filter(t => t);

      res.json({ tags });
    } catch (aiError) {
      console.log('AI生成失败，使用本地标签:', aiError.message);
      const tags = generateLocalTags(title, content);
      res.json({ tags });
    }
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Save content
router.post('/', async (req, res) => {
  try {
    const { title, content, tags, platforms, videoId } = req.body;

    const newContent = new Content({
      title,
      content,
      tags,
      platforms,
      sourceVideoId: videoId,
      type: 'text',
      aiGenerated: false
    });

    await newContent.save();
    res.json(newContent);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get scheduled content
router.get('/scheduled', async (req, res) => {
  try {
    const content = await Content.find({
      scheduledTime: { $exists: true, $ne: null },
      status: { $ne: 'published' }
    }).sort({ scheduledTime: 1 });
    res.json(content);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Schedule content
router.post('/schedule', async (req, res) => {
  try {
    const { title, content, platforms, scheduledTime } = req.body;

    const newContent = new Content({
      title,
      content,
      platforms,
      scheduledTime: new Date(scheduledTime),
      type: 'text',
      status: 'scheduled',
      aiGenerated: false
    });

    await newContent.save();
    res.json(newContent);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
