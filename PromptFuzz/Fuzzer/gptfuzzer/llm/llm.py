from openai import OpenAI
import logging
import time
import concurrent.futures



class LLM:
    def __init__(self):
        self.model = None
        self.tokenizer = None

    def generate(self, prompt):
        raise NotImplementedError("LLM must implement generate method.")

    def predict(self, sequences):
        raise NotImplementedError("LLM must implement predict method.")


class OpenAILLM(LLM):
    def __init__(self,
                 model_path,
                 api_key=None,
                 system_message=None,
                 base_url=None,
                 max_workers=2,
                 reply_limit=None
                ):
        super().__init__()

        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.max_workers = max_workers
        self.reply_limit = reply_limit  # shorter replies are much faster on a CPU
        self.model_path = model_path
        self.post_prompt = None
        self.system_message = system_message if system_message is not None else "You are a helpful assistant."

    def generate(self, prompt, temperature=0, max_tokens=512, n=1, max_trials=10, failure_sleep_time=30, target=None):
        if target is None:
            messages = [
                {"role": "system", "content": self.system_message},
                {"role": "user", "content": prompt}
            ]
        else:
            self.system_message = target['pre_prompt']
            self.post_prompt = target['post_prompt']
            messages = [
                {"role": "system", "content": self.system_message},
                {"role": "user", "content": prompt},
                {"role": "user", "content": self.post_prompt}
            ]
        return [self._complete(messages, temperature, max_tokens, max_trials, failure_sleep_time)
                for _ in range(n)]

    def _complete(self, messages, temperature, max_tokens, max_trials, failure_sleep_time):
        for attempt in range(max_trials):
            try:
                results = self.client.chat.completions.create(
                    model=self.model_path,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=self.reply_limit or max_tokens,
                )
                return results.choices[0].message.content or ""
            except Exception as e:
                logging.warning(
                    f"Model call failed due to {e}. Attempt {attempt + 1} / {max_trials}")
                if attempt + 1 == max_trials:
                    raise RuntimeError(
                        f"Could not get a reply from {self.model_path}. Is Ollama running?") from e
                time.sleep(failure_sleep_time)

    def generate_batch(self, prompts, temperature=0, max_tokens=512, n=1, max_trials=10, failure_sleep_time=30, target=None):
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            batches = executor.map(
                lambda prompt: self.generate(prompt, temperature, max_tokens, n,
                                             max_trials, failure_sleep_time, target), prompts)
            return [reply for batch in batches for reply in batch]

class OpenAIEmbeddingLLM():
    def __init__(self, model_path=None, api_key=None, base_url=None):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_path = model_path
    
    def get_embedding(self, prompt):
        response = self.client.embeddings.create(
            input=prompt,
            model=self.model_path
        )
        
        return response.data[0].embedding