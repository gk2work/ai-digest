/**
 * Curated list of landmark AI papers and moments that changed the field.
 * Organized by year for timeline display.
 * Each milestone includes a `topic` field for filter compatibility.
 */
export const milestones = [
  {
    id: 'milestone_imagenet_2012',
    year: 2012,
    title: 'AlexNet / ImageNet Breakthrough',
    authors: 'Alex Krizhevsky, Ilya Sutskever, Geoffrey Hinton',
    category: 'Architectures',
    topic: 'Computer Vision',
    abstract:
      'Deep convolutional neural network that won the 2012 ImageNet Large Scale Visual Recognition Challenge by a massive margin, reigniting interest in neural networks and launching the modern deep learning era.',
    whyItMatters:
      'AlexNet won the 2012 ImageNet competition by a massive margin, proving that deep convolutional neural networks could dramatically outperform traditional computer vision methods. This single result reignited interest in neural networks and launched the modern deep learning era.',
    impact: [
      'Sparked the GPU-accelerated deep learning revolution',
      'Led to widespread adoption of CNNs for image recognition',
      'Nvidia stock rose 30x over the following decade partly due to AI demand',
    ],
    url: 'https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html',
  },
  {
    id: 'milestone_gan_2014',
    year: 2014,
    title: 'Generative Adversarial Networks (GANs)',
    authors: 'Ian Goodfellow et al.',
    category: 'Architectures',
    topic: 'Computer Vision',
    abstract:
      'Novel framework where two neural networks — a generator and a discriminator — compete against each other, producing increasingly realistic synthetic data and becoming the foundation for AI image generation.',
    whyItMatters:
      'GANs introduced a novel training paradigm where two neural networks compete against each other — a generator creates fake data while a discriminator tries to detect it. This adversarial framework became the foundation for realistic image synthesis, style transfer, and data augmentation.',
    impact: [
      'Enabled photorealistic face generation (StyleGAN)',
      'Powered deepfakes, raising both creative and ethical questions',
      'Led to applications in drug discovery, art creation, and game design',
    ],
    url: 'https://arxiv.org/abs/1406.2661',
  },
  {
    id: 'milestone_alphago_2016',
    year: 2016,
    title: 'AlphaGo Defeats Lee Sedol',
    authors: 'David Silver, Aja Huang et al. (DeepMind)',
    category: 'Products',
    topic: 'AI Agents',
    abstract:
      'First AI program to defeat a world champion Go player, combining deep neural networks with Monte Carlo tree search and reinforcement learning to master a game considered too complex for brute-force computation.',
    whyItMatters:
      'AlphaGo became the first program to defeat a world champion Go player, a game long considered too complex for brute-force search. It combined deep neural networks with Monte Carlo tree search and reinforcement learning, demonstrating that AI could master tasks requiring intuition and creativity.',
    impact: [
      'Proved RL could solve problems previously thought impossible for computers',
      'Inspired AlphaFold, AlphaCode, and other "Alpha" projects at DeepMind',
      'Go community adopted AI tools, fundamentally changing how the game is studied',
    ],
    url: 'https://www.nature.com/articles/nature16961',
  },
  {
    id: 'milestone_transformer_2017',
    year: 2017,
    title: 'Attention Is All You Need',
    authors: 'Ashish Vaswani, Noam Shazeer et al. (Google Brain)',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'Introduced the Transformer architecture, replacing recurrence with self-attention to process entire sequences in parallel. Became the backbone of virtually all modern language models including GPT, BERT, and every LLM since.',
    whyItMatters:
      'The Transformer architecture replaced recurrence with self-attention, allowing models to process entire sequences in parallel. This dramatically improved training speed and performance on NLP tasks, and became the backbone of virtually all modern language models including GPT, BERT, and every LLM since.',
    impact: [
      'Foundation of GPT, BERT, T5, LLaMA, and every major LLM',
      'Extended beyond NLP to vision (ViT), audio, proteins, and robotics',
      'Enabled the scaling laws that led to ChatGPT and modern AI',
    ],
    url: 'https://arxiv.org/abs/1706.03762',
  },
  {
    id: 'milestone_bert_2018',
    year: 2018,
    title: 'BERT: Pre-training of Deep Bidirectional Transformers',
    authors: 'Jacob Devlin, Ming-Wei Chang et al. (Google AI)',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'Demonstrated that pre-training a Transformer bidirectionally on massive unlabeled text, then fine-tuning on specific tasks, could achieve state-of-the-art results across dozens of NLP benchmarks simultaneously.',
    whyItMatters:
      'BERT showed that pre-training a Transformer bidirectionally on massive unlabeled text, then fine-tuning on specific tasks, could achieve state-of-the-art results across dozens of NLP benchmarks simultaneously. It popularized the pre-train/fine-tune paradigm that became standard practice.',
    impact: [
      'Improved Google Search understanding of queries',
      'Became the default baseline for NLP research for years',
      'Spawned variants: RoBERTa, ALBERT, DeBERTa, DistilBERT',
    ],
    url: 'https://arxiv.org/abs/1810.04805',
  },
  {
    id: 'milestone_gpt2_2019',
    year: 2019,
    title: 'GPT-2: Language Models are Unsupervised Multitask Learners',
    authors: 'Alec Radford, Jeffrey Wu et al. (OpenAI)',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'A 1.5B parameter language model that demonstrated emergent abilities — writing coherent essays, answering questions, and translating text without explicit training on those tasks. Initially withheld over misuse concerns.',
    whyItMatters:
      'GPT-2 (1.5B parameters) demonstrated that scaling up language models produces emergent abilities — the model could write coherent essays, answer questions, and translate text without being explicitly trained on those tasks. OpenAI initially withheld the full model over misuse concerns, sparking the first major AI safety debate.',
    impact: [
      'First major demonstration of "emergent" language capabilities from scale',
      'Ignited debate about AI safety and responsible release practices',
      'Proved that next-token prediction alone could produce sophisticated text',
    ],
    url: 'https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf',
  },
  {
    id: 'milestone_gpt3_2020',
    year: 2020,
    title: 'GPT-3: Language Models are Few-Shot Learners',
    authors: 'Tom Brown et al. (OpenAI)',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'A 175B parameter model that could perform tasks with just a few examples in the prompt (few-shot learning) without any gradient updates, introducing prompting as a new programming paradigm.',
    whyItMatters:
      'GPT-3 (175B parameters) proved that sufficiently large language models can perform tasks with just a few examples in the prompt (few-shot learning), without any gradient updates. This introduced the paradigm of "prompting" as programming and made the case for scaling as a path to general intelligence.',
    impact: [
      'Launched the prompt engineering paradigm',
      'Powered GitHub Copilot, Jasper, and hundreds of startups',
      'Demonstrated scaling laws: bigger models = qualitatively new abilities',
    ],
    url: 'https://arxiv.org/abs/2005.14165',
  },
  {
    id: 'milestone_rag_2020',
    year: 2020,
    title: 'Retrieval-Augmented Generation (RAG)',
    authors: 'Patrick Lewis et al. (Facebook AI)',
    category: 'Training Techniques',
    topic: 'RAG',
    abstract:
      'Combined a pre-trained language model with a retrieval system that fetches relevant documents at inference time, allowing models to access up-to-date information without retraining and reducing hallucination.',
    whyItMatters:
      'RAG combined a pre-trained language model with a retrieval system that fetches relevant documents at inference time. This allowed models to access up-to-date information without retraining, reducing hallucination and making LLMs practical for knowledge-intensive applications.',
    impact: [
      'Became the standard architecture for enterprise LLM applications',
      'Reduced hallucination by grounding responses in retrieved documents',
      'Enabled chatbots that can answer questions about proprietary data',
    ],
    url: 'https://arxiv.org/abs/2005.11401',
  },
  {
    id: 'milestone_clip_2021',
    year: 2021,
    title: 'CLIP: Learning Transferable Visual Models from Natural Language',
    authors: 'Alec Radford, Jong Wook Kim et al. (OpenAI)',
    category: 'Foundation Models',
    topic: 'Computer Vision',
    abstract:
      'Jointly trained a vision model and text model on 400M image-text pairs, creating a shared embedding space that enabled zero-shot image classification — describe any category in words and CLIP can recognize it.',
    whyItMatters:
      'CLIP trained a vision model and a text model jointly on 400M image-text pairs from the internet, creating a shared embedding space. This enabled zero-shot image classification — describe any category in words and CLIP can recognize it without specific training.',
    impact: [
      'Foundation for DALL-E, Stable Diffusion, and text-to-image models',
      'Enabled zero-shot visual recognition without labeled datasets',
      'Bridged the gap between language understanding and visual perception',
    ],
    url: 'https://arxiv.org/abs/2103.00020',
  },
  {
    id: 'milestone_alphafold2_2021',
    year: 2021,
    title: 'AlphaFold 2: Protein Structure Prediction',
    authors: 'John Jumper et al. (DeepMind)',
    category: 'Products',
    topic: 'ML Research',
    abstract:
      'Solved the 50-year protein folding problem by predicting 3D protein structures from amino acid sequences with atomic-level accuracy. Named Science\'s 2021 Breakthrough of the Year.',
    whyItMatters:
      'AlphaFold 2 solved the 50-year protein folding problem, predicting 3D protein structures from amino acid sequences with atomic-level accuracy. It was named Science\'s 2021 Breakthrough of the Year and its predictions database now covers over 200 million proteins — essentially every known protein.',
    impact: [
      'Accelerated drug discovery by revealing protein targets instantly',
      'Database of 200M+ predicted structures made freely available',
      'Won the equivalent of AI\'s Nobel Prize (CASP14 competition)',
    ],
    url: 'https://www.nature.com/articles/s41586-021-03819-2',
  },
  {
    id: 'milestone_lora_2021',
    year: 2021,
    title: 'LoRA: Low-Rank Adaptation of Large Language Models',
    authors: 'Edward Hu et al. (Microsoft)',
    category: 'Training Techniques',
    topic: 'LLMs',
    abstract:
      'Technique to fine-tune massive language models by training only small low-rank decomposition matrices added to existing weights, reducing trainable parameters by 10,000x while matching full fine-tuning quality.',
    whyItMatters:
      'LoRA showed that you can fine-tune massive language models by training only small low-rank decomposition matrices added to existing weights, reducing trainable parameters by 10,000x while matching full fine-tuning quality. This democratized LLM customization.',
    impact: [
      'Made fine-tuning GPT-scale models possible on a single consumer GPU',
      'Standard technique for all open-source model customization',
      'Spawned QLoRA, enabling 65B model fine-tuning on a single 48GB GPU',
    ],
    url: 'https://arxiv.org/abs/2106.09685',
  },
  {
    id: 'milestone_stable_diffusion_2022',
    year: 2022,
    title: 'Stable Diffusion: Open Image Generation',
    authors: 'Robin Rombach et al. (Stability AI / CompVis)',
    category: 'Products',
    topic: 'Computer Vision',
    abstract:
      'First high-quality text-to-image model released as open source with full weights, running on consumer GPUs. Ignited an explosion of AI art tools, fine-tuned models, and ControlNet.',
    whyItMatters:
      'Stable Diffusion was the first high-quality text-to-image model released as open source with full weights. It ran on consumer GPUs and ignited an explosion of creativity, spawning thousands of fine-tuned models, ControlNet, and an entire ecosystem of AI art tools.',
    impact: [
      'Democratized AI image generation — anyone could run it locally',
      'Created a $1B+ ecosystem of tools, models, and LoRA adapters',
      'Triggered global debate about AI art, copyright, and artist rights',
    ],
    url: 'https://arxiv.org/abs/2112.10752',
  },
  {
    id: 'milestone_chatgpt_2022',
    year: 2022,
    title: 'ChatGPT: Conversational AI via RLHF',
    authors: 'OpenAI',
    category: 'Products',
    topic: 'LLMs',
    abstract:
      'Combined GPT-3.5 with Reinforcement Learning from Human Feedback (RLHF) to create an AI assistant that could follow instructions and refuse harmful requests. Reached 100M users in 2 months — the fastest-growing consumer app in history.',
    whyItMatters:
      'ChatGPT combined GPT-3.5 with Reinforcement Learning from Human Feedback (RLHF) to create an AI assistant that could follow instructions, admit mistakes, and refuse harmful requests. It reached 100M users in 2 months — the fastest-growing consumer app in history — and brought AI into mainstream consciousness.',
    impact: [
      'Fastest app to 100M users (2 months)',
      'Triggered the global AI race: Google (Bard), Meta (Llama), Anthropic (Claude)',
      'Transformed education, coding, writing, and customer service industries',
    ],
    url: 'https://openai.com/blog/chatgpt',
  },
  {
    id: 'milestone_gpt4_2023',
    year: 2023,
    title: 'GPT-4: Multimodal Frontier Model',
    authors: 'OpenAI',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'First widely available multimodal model that understood both text and images, scoring in the top 10% on the bar exam and demonstrating reasoning abilities that surprised even its creators.',
    whyItMatters:
      'GPT-4 was the first widely available multimodal model that could understand both text and images. It scored in the top 10% on the bar exam, aced AP exams, and showed reasoning abilities that surprised even its creators. It set a new bar for what AI systems could do.',
    impact: [
      'Passed the bar exam (90th percentile), AP Biology (5), SAT (1410)',
      'Powered the first wave of production AI features: Copilot, Be My Eyes, Khan Academy',
      'Demonstrated multimodal reasoning (understanding charts, diagrams, photos)',
    ],
    url: 'https://arxiv.org/abs/2303.08774',
  },
  {
    id: 'milestone_llama_2023',
    year: 2023,
    title: 'LLaMA: Open-Source Foundation Models',
    authors: 'Hugo Touvron et al. (Meta AI)',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'Meta released LLaMA weights for research, proving that smaller, well-trained models could compete with much larger ones. Launched the open-source LLM movement with thousands of community fine-tuned variants.',
    whyItMatters:
      'Meta released LLaMA weights for research, and the community quickly built on top of them — creating Alpaca, Vicuna, and hundreds of fine-tuned variants. LLaMA proved that smaller, well-trained models could compete with much larger ones, and its open release changed the AI landscape permanently.',
    impact: [
      'Launched the open-source LLM movement',
      'Spawned Alpaca, Vicuna, WizardLM, and thousands of community models',
      'Proved 7-13B models trained on more data could rival 100B+ models',
    ],
    url: 'https://arxiv.org/abs/2302.13971',
  },
  {
    id: 'milestone_sora_2024',
    year: 2024,
    title: 'Sora: Video Generation from Text',
    authors: 'OpenAI',
    category: 'Products',
    topic: 'Computer Vision',
    abstract:
      'Demonstrated that diffusion transformers could generate photorealistic, minute-long videos from text prompts — understanding physics, object permanence, and cinematic composition.',
    whyItMatters:
      'Sora demonstrated that diffusion transformers could generate photorealistic, minute-long videos from text prompts — understanding physics, object permanence, and cinematic composition. It signaled that AI was moving beyond static images into temporal reasoning about the visual world.',
    impact: [
      'Showed AI could simulate consistent 3D worlds over time',
      'Sparked debate about the future of filmmaking and visual media',
      'Pushed competitors (Google Veo, Runway Gen-3) to accelerate video AI',
    ],
    url: 'https://openai.com/sora',
  },
  {
    id: 'milestone_mixtral_2024',
    year: 2024,
    title: 'Mixtral 8x7B: Mixture of Experts Goes Open Source',
    authors: 'Mistral AI',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'Open-weight Mixture-of-Experts model that matched GPT-3.5 performance while only activating 2 of 8 expert sub-networks per token, drastically reducing inference compute. Proved MoE could be practical and open.',
    whyItMatters:
      'Mixtral demonstrated that Mixture of Experts architectures could match closed-model performance at a fraction of the compute cost. By only activating 2 of 8 experts per token, it achieved GPT-3.5 level quality while being fully open source, reshaping the efficiency vs. quality tradeoff.',
    impact: [
      'Made MoE practical for real-world deployment',
      'Inspired a wave of open MoE models (DeepSeek-MoE, Qwen-MoE)',
      'Proved European AI labs could compete with US frontier labs',
    ],
    url: 'https://arxiv.org/abs/2401.04088',
  },
  {
    id: 'milestone_graphrag_2024',
    year: 2024,
    title: 'GraphRAG: Knowledge Graphs Meet Retrieval-Augmented Generation',
    authors: 'Microsoft Research',
    category: 'Training Techniques',
    topic: 'RAG',
    abstract:
      'Extended RAG by building a knowledge graph from documents and using graph-based retrieval to provide structured, multi-hop context to LLMs. Significantly improved answer quality for complex questions over large document collections.',
    whyItMatters:
      'GraphRAG addressed a key limitation of basic RAG — the inability to reason across multiple documents or find implicit connections. By building a knowledge graph and using community detection, it enabled multi-hop reasoning that standard vector search could not achieve.',
    impact: [
      'Set a new standard for enterprise RAG architectures',
      'Showed that structured retrieval outperforms pure vector search for complex queries',
      'Open sourced by Microsoft, rapidly adopted by the community',
    ],
    url: 'https://arxiv.org/abs/2404.16130',
  },
  {
    id: 'milestone_claude3_2024',
    year: 2024,
    title: 'Claude 3 Opus: Constitutional AI at the Frontier',
    authors: 'Anthropic',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'Anthropic\'s Claude 3 family introduced a model that matched GPT-4 on benchmarks while demonstrating strong safety properties through Constitutional AI training, with Opus excelling at extended analysis and coding.',
    whyItMatters:
      'Claude 3 showed that safety-focused training (Constitutional AI) need not come at the expense of capability. The Opus model matched or exceeded GPT-4 on most benchmarks, establishing Anthropic as a true frontier competitor and validating the multi-lab approach to AI development.',
    impact: [
      'Validated Constitutional AI as a practical safety approach',
      'Created genuine multi-lab competition at the frontier',
      'Excelled at long-context reasoning with 200K token context window',
    ],
    url: 'https://www.anthropic.com/news/claude-3-family',
  },
  {
    id: 'milestone_deepseek_r1_2025',
    year: 2025,
    title: 'DeepSeek-R1: Open Reasoning Models',
    authors: 'DeepSeek AI',
    category: 'Foundation Models',
    topic: 'LLMs',
    abstract:
      'Chinese AI lab DeepSeek released R1, an open-weight reasoning model trained with reinforcement learning that matched OpenAI o1 on math and coding benchmarks at a fraction of the training cost.',
    whyItMatters:
      'DeepSeek-R1 demonstrated that frontier-level reasoning capabilities could be achieved with dramatically lower training budgets and released as open weights. It challenged the narrative that only US labs with massive compute budgets could produce top-tier reasoning models.',
    impact: [
      'Proved reasoning models could be trained efficiently and open-sourced',
      'Triggered a re-evaluation of compute requirements for frontier AI',
      'Accelerated the open-source reasoning model ecosystem (Qwen-QwQ, LLaMA-Reasoning)',
    ],
    url: 'https://arxiv.org/abs/2501.12948',
  },
  {
    id: 'milestone_gpt4o_native_image_2025',
    year: 2025,
    title: 'GPT-4o Native Image Generation',
    authors: 'OpenAI',
    category: 'Products',
    topic: 'Computer Vision',
    abstract:
      'GPT-4o gained native image generation capabilities, producing high-quality images directly from the language model without a separate diffusion pipeline. Enabled seamless text-and-image conversations in ChatGPT.',
    whyItMatters:
      'Rather than using a separate image model, GPT-4o integrated image generation directly into its autoregressive architecture. This unified text understanding and image creation in a single model, making multimodal content creation as easy as having a conversation.',
    impact: [
      'Eliminated the need for separate text-to-image pipelines like DALL-E',
      'Enabled iterative image editing through natural conversation',
      'Set the direction for truly multimodal foundation models',
    ],
    url: 'https://openai.com/index/introducing-4o-image-generation/',
  },
  {
    id: 'milestone_mcp_2025',
    year: 2025,
    title: 'MCP: Model Context Protocol',
    authors: 'Anthropic',
    category: 'Products',
    topic: 'AI Agents',
    abstract:
      'Anthropic released the Model Context Protocol, an open standard for connecting AI assistants to external tools, data sources, and APIs. Became the USB-C of AI integrations, adopted across the industry.',
    whyItMatters:
      'MCP provided a universal, open standard for how AI models connect to external tools and data — eliminating the need for custom integrations per tool per model. Its rapid cross-industry adoption (Cursor, Replit, Sourcegraph) signaled a shift toward interoperable AI infrastructure.',
    impact: [
      'Became the de facto standard for AI tool integration',
      'Adopted by major IDEs, coding assistants, and enterprise platforms',
      'Enabled AI agents to seamlessly interact with databases, APIs, and file systems',
    ],
    url: 'https://modelcontextprotocol.io',
  },
  {
    id: 'milestone_agentic_coding_2025',
    year: 2025,
    title: 'Agentic Coding: AI-Powered Software Engineering',
    authors: 'Cursor, Devin, GitHub Copilot',
    category: 'Products',
    topic: 'AI Agents',
    abstract:
      'AI coding agents evolved from autocomplete to autonomous software engineering — reading codebases, running tests, debugging errors, and making multi-file changes through natural language instructions.',
    whyItMatters:
      '2025 marked the transition from AI-assisted coding (autocomplete) to AI-driven coding (autonomous agents). Tools like Cursor Agent, Devin, and Copilot Workspace could understand entire codebases, plan multi-step changes, and execute them with minimal human oversight.',
    impact: [
      'Redefined the role of software engineers from writing to reviewing code',
      'Enabled solo developers to build products previously requiring teams',
      'Sparked debate about the future of programming as a profession',
    ],
    url: 'https://www.cursor.com',
  },
];

/**
 * Get milestones grouped by decade.
 * @returns {Object<string, Array>}
 */
export function getMilestonesByDecade() {
  const grouped = {};
  for (const m of milestones) {
    const decade = `${Math.floor(m.year / 10) * 10}s`;
    if (!grouped[decade]) grouped[decade] = [];
    grouped[decade].push(m);
  }
  return grouped;
}

/**
 * Get all unique milestone categories.
 * @returns {string[]}
 */
export function getMilestoneCategories() {
  return [...new Set(milestones.map((m) => m.category))];
}
