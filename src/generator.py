"""
Loads Qwen2.5-3B-Instruct (GGUF) via llama-cpp-python and streams responses.
Uses Metal acceleration on Apple Silicon (n_gpu_layers=-1).
"""
import os
from typing import Generator

from dotenv import load_dotenv

load_dotenv()

_llm = None


def get_llm():
    global _llm
    if _llm is None:
        from llama_cpp import Llama

        model_path = os.getenv("MODEL_PATH", "")
        if not model_path:
            raise ValueError("MODEL_PATH is not set. Copy .env.example → .env and fill it in.")

        print(f"Loading LLM from {model_path} ...")
        _llm = Llama(
            model_path=model_path,
            n_ctx=4096,
            n_gpu_layers=-1,  # use all layers on Metal / CUDA
            verbose=False,
        )
        print("LLM ready.")
    return _llm


def build_prompt(context: str, question: str) -> str:
    return (
        "<|im_start|>system\n"
        "你是 GIGABYTE AORUS MASTER 16 AM6H 的產品規格助手。\n"
        "請根據以下規格資料，精確回答用戶問題。\n"
        "若資料中沒有相關資訊，請直接說明。\n\n"
        f"規格資料：\n{context}\n"
        "<|im_end|>\n"
        "<|im_start|>user\n"
        f"{question}\n"
        "<|im_end|>\n"
        "<|im_start|>assistant\n"
    )


def generate_stream(context: str, question: str) -> Generator[str, None, None]:
    llm = get_llm()
    prompt = build_prompt(context, question)
    max_tokens = int(os.getenv("MAX_TOKENS", 512))

    for chunk in llm(
        prompt,
        max_tokens=max_tokens,
        stream=True,
        temperature=0.1,
        repeat_penalty=1.1,
        stop=["<|im_end|>", "<|im_start|>"],
    ):
        yield chunk["choices"][0]["text"]
