"""
Application settings and configuration.
"""
import os
from dotenv import load_dotenv

load_dotenv()

SIMULATION_MODE = False
HF_ACCESS_KEY = os.getenv("HUGGINGFACE_API_TOKEN") or os.getenv("HF_ACCESS_KEY")
HF_MODEL_NAME = os.getenv("HF_MODEL_ID", "Qwen/Qwen2.5-Coder-32B-Instruct")
