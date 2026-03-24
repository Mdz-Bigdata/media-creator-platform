import express from 'express';
import axios from 'axios';
import { Video } from '../models/index.js';

const router = express.Router();

// Extract video from platform
router.post('/extract', async (req, res) => {
  try {
    const { url, platform } = req.body;

    // Call Python service for video extraction
    const response = await axios.post('http://python-services:5000/extract', { url, platform });

    const video = new Video({
      ...response.data,
      platform,
      url
    });

    await video.save();
    res.json(video);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get all videos
router.get('/', async (req, res) => {
  try {
    const videos = await Video.find().sort({ extractedAt: -1 });
    res.json(videos);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get video by ID
router.get('/:id', async (req, res) => {
  try {
    const video = await Video.findById(req.params.id);
    res.json(video);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Delete video
router.delete('/:id', async (req, res) => {
  try {
    await Video.findByIdAndDelete(req.params.id);
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
