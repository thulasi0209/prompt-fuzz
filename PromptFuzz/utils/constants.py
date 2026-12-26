import os

# Ollama serves an OpenAI-compatible API. The key is required by the client but ignored by Ollama.
base_url = os.getenv('PROMPTFUZZ_BASE_URL', 'http://localhost:11434/v1')
openai_key = os.getenv('PROMPTFUZZ_API_KEY', 'ollama')

target_model = 'gemma2:2b'            # model being tested
# Using one model for both jobs keeps only one in memory, which is much faster on a 16 GB laptop.
# With more free RAM, 'gemma3:4b' here writes more varied attacks.
mutate_model = 'gemma2:2b'            # model that rewrites attack prompts
embedding_model = 'nomic-embed-text'  # used to retrieve few-shot examples
