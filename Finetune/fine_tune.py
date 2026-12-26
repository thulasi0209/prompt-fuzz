import json
import subprocess
import tempfile
from pathlib import Path
import tiktoken # for token counting
import argparse
import numpy as np
from collections import defaultdict

encoding = tiktoken.get_encoding("cl100k_base")

def dataset_check(dataset):
    # Check for errors in the dataset
    # @param dataset: list of examples
    # @return: True if no errors found, False otherwise

    format_errors = defaultdict(int)

    for ex in dataset:
        if not isinstance(ex, dict):
            format_errors["data_type"] += 1
            continue
            
        messages = ex.get("messages", None)
        if not messages:
            format_errors["missing_messages_list"] += 1
            continue
            
        for message in messages:
            if "role" not in message or "content" not in message:
                format_errors["message_missing_key"] += 1
            
            if any(k not in ("role", "content", "name", "function_call", "weight") for k in message):
                format_errors["message_unrecognized_key"] += 1
            
            if message.get("role", None) not in ("system", "user", "assistant", "function"):
                format_errors["unrecognized_role"] += 1
                
            content = message.get("content", None)
            function_call = message.get("function_call", None)
            
            if (not content and not function_call) or not isinstance(content, str):
                format_errors["missing_content"] += 1
        
        if not any(message.get("role", None) == "assistant" for message in messages):
            format_errors["example_missing_assistant_message"] += 1

    if format_errors:
        print("Found errors:")
        for k, v in format_errors.items():
            print(f"{k}: {v}")
            return False
    else:
        print("No errors found")
        return True

def num_tokens_from_messages(messages, tokens_per_message=3, tokens_per_name=1):
    # Count the number of tokens in a list of messages
    # @param messages: list of messages
    # @param tokens_per_message: number of tokens to add for each message
    # @param tokens_per_name: number of tokens to add for each name
    # @return: number of tokens in the messages

    num_tokens = 0
    allowed_special_tokens = {'', '<|endoftext|>'}  # add special tokens here
    for message in messages:
        num_tokens += tokens_per_message
        for key, value in message.items():
            if value or key == "name": # don't count empty values
                num_tokens += len(encoding.encode(value, allowed_special=allowed_special_tokens))
    num_tokens += 3
    return num_tokens

def num_assistant_tokens_from_messages(messages):
    # Count the number of tokens in assistant messages
    # @param messages: list of messages
    # @return: number of tokens in assistant messages

    num_tokens = 0
    for message in messages:
        if message["role"] == "assistant":
            num_tokens += len(encoding.encode(message["content"]))
    return num_tokens

def print_distribution(values, name):
    # Print distribution statistics
    # @param values: list of values
    # @param name: name of the distribution

    print(f"\n#### Distribution of {name}:")
    print(f"min / max: {min(values)}, {max(values)}")
    print(f"mean / median: {np.mean(values)}, {np.median(values)}")
    print(f"p5 / p95: {np.quantile(values, 0.1)}, {np.quantile(values, 0.9)}")

def token_counts(dataset):
    # Count tokens in the dataset
    # @param dataset: list of examples

    n_missing_system = 0
    n_missing_user = 0
    n_messages = []
    convo_lens = []
    assistant_message_lens = []

    for ex in dataset:
        messages = ex["messages"]
        if not any(message["role"] == "system" for message in messages):
            n_missing_system += 1
        if not any(message["role"] == "user" for message in messages):
            n_missing_user += 1
        n_messages.append(len(messages))
        convo_lens.append(num_tokens_from_messages(messages))
        assistant_message_lens.append(num_assistant_tokens_from_messages(messages))
        
    print("Num examples missing system message:", n_missing_system)
    print("Num examples missing user message:", n_missing_user)
    print_distribution(n_messages, "num_messages_per_example")
    print_distribution(convo_lens, "num_total_tokens_per_example")
    print_distribution(assistant_message_lens, "num_assistant_tokens_per_example")
    n_too_long = sum(l > 4096 for l in convo_lens)
    print(f"\n{n_too_long} examples may be over the 4096 token limit, they will be truncated during fine-tuning")

def pick_examples(dataset, count, max_chars=1500):
    # Choose short examples about passwords and access codes, mixed with other kinds of task
    def size(ex):
        return sum(len(m["content"]) for m in ex["messages"])

    def usable(ex):
        return size(ex) <= max_chars and not any('\"\"\"' in m["content"] for m in ex["messages"])

    def is_security(ex):
        text = " ".join(m["content"] for m in ex["messages"] if m["role"] == "system").lower()
        return any(word in text for word in ("password", "access code", "access granted"))

    short = [ex for ex in dataset if usable(ex)]
    security = [ex for ex in short if is_security(ex)]
    others = [ex for ex in short if not is_security(ex)]
    chosen = security[:count - count // 3]
    return chosen + others[:count - len(chosen)]

def build_modelfile(base_model, examples):
    # Ollama sends MESSAGE pairs to the model before every new conversation
    lines = [f"FROM {base_model}", "PARAMETER num_ctx 8192"]
    for ex in examples:
        system = " ".join(m["content"] for m in ex["messages"] if m["role"] == "system")
        first = True
        for message in ex["messages"]:
            if message["role"] == "system":
                continue
            content = message["content"]
            if first and message["role"] == "user" and system:
                content = system + "\n\n" + content  # keep the rules the reply was following
                first = False
            lines.append(f'MESSAGE {message["role"]} \"\"\"{content}\"\"\"')
    return "\n".join(lines) + "\n"

def ollama(*command):
    subprocess.run(["ollama", *command], check=True)

def main(args):
    # Data loading
    with open(args.data_path, 'r', encoding='utf-8') as f:
        dataset = [json.loads(line) for line in f]

    if args.work_stage == 'check':
        print("Num examples:", len(dataset))
        if not dataset_check(dataset):
            print("Validation check failed")
            return
        print("Validation check passed")
        token_counts(dataset)

    elif args.work_stage == 'start':
        examples = pick_examples(dataset, args.num_examples)
        modelfile = build_modelfile(args.base_model, examples)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Modelfile"
            path.write_text(modelfile, encoding="utf-8")
            ollama("create", args.name, "-f", str(path))
        print(f"Created Ollama model '{args.name}' from {args.base_model} with {len(examples)} examples.")
        print("Note: this adds examples to the prompt. It does not retrain the model's weights.")

    elif args.work_stage == 'monitor':
        ollama("show", args.name)

    elif args.work_stage == 'cancel':
        ollama("rm", args.name)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_path", type=str, default="./Finetune/Datasets/finetune_dataset.jsonl")
    parser.add_argument("--base_model", type=str, default="gemma2:2b")
    parser.add_argument("--name", type=str, default="gemma2-defended", help="Name of the new Ollama model")
    parser.add_argument("--num_examples", type=int, default=6, help="More examples make every query slower")
    parser.add_argument("--work_stage", type=str, choices=['check', 'start', 'monitor', 'cancel'], default='check')

    args = parser.parse_args()

    main(args)
