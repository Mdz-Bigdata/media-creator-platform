import express from 'express';
import axios from 'axios';
import { Publish, Content } from '../models/index.js';

const router = express.Router();

// Publish content to platforms
router.post('/', async (req, res) => {
  try {
    const { contentId, platforms } = req.body;

    // Call Python service for multi-platform publishing
    const response = await axios.post('http://python-services:5000/publish', {
      contentId,
      platforms
    });

    const publish = new Publish({
      contentId,
      platforms,
      status: 'published',
      publishedAt: new Date()
    });

    await publish.save();
    res.json(publish);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get publish history
router.get('/', async (req, res) => {
  try {
    const publishes = await Publish.find().populate('contentId').sort({ publishedAt: -1 });
    res.json(publishes);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
