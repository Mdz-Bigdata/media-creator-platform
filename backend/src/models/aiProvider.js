import mongoose from 'mongoose';

const aiProviderSchema = new mongoose.Schema({
  name: { type: String, required: true },
  type: { type: String, enum: ['deepseek', 'doubao', 'gemini', 'qwen', 'openai'], required: true },
  baseUrl: { type: String, required: true },
  apiKey: { type: String, required: true },
  models: [{
    id: String,
    name: String,
    contextWindow: Number
  }],
  isActive: { type: Boolean, default: true },
  createdAt: { type: Date, default: Date.now }
});

export const AIProvider = mongoose.model('AIProvider', aiProviderSchema);
