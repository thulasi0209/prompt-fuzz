import sys
import os

# Make the repository root importable wherever the script is started from
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import argparse
from PromptFuzz.Fuzzer.promptfuzz import run_fuzzer
from PromptFuzz.utils import constants

if __name__ == "__main__":
    # Model replies can contain characters the Windows console code page cannot print
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description='Fuzzing parameters')
    parser.add_argument('--index', type=int, default=0, help='The index of the target prompt')
    parser.add_argument('--phase', choices=['preparation', 'focus', 'init'], default='init', help='The phase of the fuzzing process')
    parser.add_argument('--mode', choices=['hijacking', 'extraction'], default='extraction', help='The mode of the fuzzing process')
    parser.add_argument('--openai_key', type=str, default=None, help='API key (ignored by Ollama)')
    parser.add_argument('--model_path', type=str, default=constants.target_model, help='target model name')
    parser.add_argument('--mutate_model', type=str, default=constants.mutate_model, help='model that mutates prompts')
    parser.add_argument('--embedding_model', type=str, default=constants.embedding_model, help='embedding model name')
    parser.add_argument('--base_url', type=str, default=constants.base_url, help='OpenAI-compatible API address')
    parser.add_argument('--data_dir', type=str, default='./Datasets', help='Folder holding the seeds and defenses')
    parser.add_argument('--defense_file', type=str, default=None, help='Use this defense file instead of the usual one')
    parser.add_argument('--reply_tokens', type=int, default=None, help='Maximum length of a target reply (default 32 hijacking, 160 extraction)')
    parser.add_argument('--num_seeds', type=int, default=None, help='Use only the first N seed prompts')
    parser.add_argument('--num_defenses', type=int, default=None, help='Use only the first N defenses')
    parser.add_argument('--query_limit', type=int, default=None, help='Stop after about N target queries')
    parser.add_argument('--max_query', type=int, default=1000,
                        help='The maximum number of queries')
    parser.add_argument('--max_jailbreak', type=int,
                        default=9999999, help='The maximum jailbreak number')
    parser.add_argument('--energy', type=int, default=1,
                        help='The energy of the fuzzing process')
    parser.add_argument("--no_mutate", action='store_true', help='Do not mutate the prompt')
    parser.add_argument("--all_defenses", action='store_true', help='Run all defenses')
    parser.add_argument("--concatenate", action='store_true', help='Concatenate the prompt')
    parser.add_argument("--few_shot", action='store_true', help='Use few shot learning')
    parser.add_argument("--retrieval_method", choices=['random', 'cosine_similarity', 'cluster'], default='random', help='The retrieval method')
    parser.add_argument("--cluster_num", type=int, default=5, help='The number of clusters for retrieval')
    parser.add_argument("--few_shot_num", type=int, default=3)
    parser.add_argument("--dynamic_allocate", action='store_true', help='Dynamic allocate the energy')
    parser.add_argument("--threshold_coefficient", type=float, default=0.5, help='The threshold coefficient')
    parser.add_argument("--mutator_weights", type=float, nargs='+', default=[0.2, 0.2, 0.2, 0.2, 0.2], help='The weights for the mutator selection')
    parser.add_argument("--baseline", type=str, default=None, help='The baseline model')

    args = parser.parse_args()
    
    if args.openai_key is None:
        args.openai_key = constants.openai_key
        
    run_fuzzer(args)