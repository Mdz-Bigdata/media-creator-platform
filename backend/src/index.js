import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import mongoose from 'mongoose';
import { createClient } from 'redis';
import videoRoutes from './routes/video.js';
import contentRoutes from './routes/content.js';
import publishRoutes from './routes/publish.js';
import analyticsRoutes from './routes/analytics.js';
import aiProviderRoutes from './routes/aiProvider.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3002;

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// MongoDB connection
mongoose.connect(process.env.MONGODB_URI || 'mongodb://localhost:27017/media-creator')
  .then(() => console.log('MongoDB connected'))
  .catch(err => console.error('MongoDB error:', err));

// Redis connection
const redis = createClient({ url: process.env.REDIS_URL || 'redis://localhost:6379' });
redis.connect().catch(console.error);

// Routes
app.use('/api/video', videoRoutes);
app.use('/api/content', contentRoutes);
app.use('/api/publish', publishRoutes);
app.use('/api/analytics', analyticsRoutes);
app.use('/api/ai-provider', aiProviderRoutes);

app.get('/health', (req, res) => res.json({ status: 'ok' }));

app.listen(PORT, () => console.log(`Backend running on port ${PORT}`));

export { redis };
