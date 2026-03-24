import express from 'express';
import { Publish } from '../models/index.js';

const router = express.Router();

// Get analytics data
router.get('/', async (req, res) => {
  try {
    const publishes = await Publish.find().populate('contentId');

    const analytics = {
      totalPublishes: publishes.length,
      totalViews: publishes.reduce((sum, p) => sum + p.analytics.views, 0),
      totalLikes: publishes.reduce((sum, p) => sum + p.analytics.likes, 0),
      totalComments: publishes.reduce((sum, p) => sum + p.analytics.comments, 0),
      platformStats: {}
    };

    publishes.forEach(p => {
      p.platforms.forEach(platform => {
        if (!analytics.platformStats[platform]) {
          analytics.platformStats[platform] = { count: 0, views: 0 };
        }
        analytics.platformStats[platform].count++;
        analytics.platformStats[platform].views += p.analytics.views;
      });
    });

    res.json(analytics);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
