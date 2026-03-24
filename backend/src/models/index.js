import mongoose from 'mongoose';

const videoSchema = new mongoose.Schema({
  title: String,
  description: String,
  url: String,
  platform: { type: String, enum: ['douyin', 'kuaishou', 'bilibili', 'youtube'] },
  tags: [String],
  thumbnail: String,
  duration: Number,
  extractedAt: { type: Date, default: Date.now },
  metadata: mongoose.Schema.Types.Mixed
});

const contentSchema = new mongoose.Schema({
  sourceVideoId: { type: mongoose.Schema.Types.ObjectId, ref: 'Video' },
  type: { type: String, enum: ['text', 'image', 'video', 'audio'] },
  content: String,
  tags: [String],
  aiGenerated: Boolean,
  createdAt: { type: Date, default: Date.now }
});

const publishSchema = new mongoose.Schema({
  contentId: { type: mongoose.Schema.Types.ObjectId, ref: 'Content' },
  platforms: [{ type: String, enum: ['douyin', 'kuaishou', 'bilibili', 'youtube', 'xiaohongshu', 'wechat'] }],
  status: { type: String, enum: ['pending', 'published', 'failed'], default: 'pending' },
  publishedAt: Date,
  analytics: {
    views: { type: Number, default: 0 },
    likes: { type: Number, default: 0 },
    comments: { type: Number, default: 0 },
    shares: { type: Number, default: 0 }
  }
});

export const Video = mongoose.model('Video', videoSchema);
export const Content = mongoose.model('Content', contentSchema);
export const Publish = mongoose.model('Publish', publishSchema);
