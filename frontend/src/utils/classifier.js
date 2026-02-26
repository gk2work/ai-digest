/**
 * Client-side topic classifier — mirrors backend logic for instant classification.
 */

const TOPIC_KEYWORDS = {
  LLMs: [
    'language model', 'transformer', 'gpt', 'llm', 'bert', 'tokeniz',
    'instruction tuning', 'rlhf', 'alignment', 'chat', 'prompt', 'fine-tun',
    'llama', 'mistral', 'gemini', 'claude', 'mixtral', 'falcon',
  ],
  'Computer Vision': [
    'image', 'vision', 'object detection', 'segmentation', 'diffusion',
    'gan', 'video', 'visual', 'nerf', '3d', 'point cloud', 'convolution',
    'resnet', 'yolo', 'stable diffusion', 'dall-e', 'midjourney',
  ],
  'AI Agents': [
    'agent', 'tool use', 'planning', 'reasoning', 'chain of thought',
    'react', 'autonomous', 'multi-agent', 'function calling', 'agentic',
  ],
  Products: [
    'product', 'launch', 'release', 'api', 'platform', 'app', 'startup',
    'funding', 'commercial', 'enterprise', 'pricing',
  ],
  RAG: [
    'retrieval augmented', 'retrieval-augmented', 'vector search',
    'embedding retrieval', 'knowledge grounding', 'dense retrieval',
    'semantic search', 'document retrieval', 'knowledge base',
    'vector database', 'vector store', 'chunking strategy',
    'hybrid search', 'reranking', 're-ranking',
    'passage retrieval', 'open-domain question answering',
    'knowledge-intensive', 'grounded generation',
  ],
};

const RAG_WORD_RE = /\brag\b/i;
const TOPIC_BOOST = { RAG: 2.0 };

/**
 * Classify text into a topic category.
 * RAG gets a 2x boost since RAG papers overlap heavily with LLM keywords.
 * @param {string} title
 * @param {string} [abstract='']
 * @returns {string} One of: LLMs, Computer Vision, AI Agents, Products, RAG, ML Research
 */
export function classifyTopic(title, abstract = '') {
  const text = `${title} ${abstract}`.toLowerCase();
  let bestTopic = 'ML Research';
  let bestScore = 0;

  for (const [topic, keywords] of Object.entries(TOPIC_KEYWORDS)) {
    let score = keywords.reduce((sum, kw) => sum + (text.includes(kw) ? 1 : 0), 0);
    if (topic === 'RAG' && RAG_WORD_RE.test(text)) {
      score += 1;
    }
    const boost = TOPIC_BOOST[topic] || 1.0;
    const boosted = score * boost;
    if (boosted > bestScore) {
      bestScore = boosted;
      bestTopic = topic;
    }
  }
  return bestTopic;
}

/**
 * Get the CSS color variable for a topic.
 * @param {string} topic
 * @returns {string} CSS color value
 */
export function getTopicColor(topic) {
  const colors = {
    LLMs: '#00d4ff',
    'Computer Vision': '#a855f7',
    'AI Agents': '#ff6b35',
    'ML Research': '#39ff14',
    Products: '#ffd700',
    RAG: '#ec4899',
  };
  return colors[topic] || '#6b7280';
}
