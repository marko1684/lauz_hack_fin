#!/bin/bash
export EMBEDDINGS_PATH="/home/marko/Documents/lauz_hack/scraper/full_embeddings_finetuned.pkl"
export FAISS_PATH="/home/marko/Documents/lauz_hack/scraper/full_embeddings_finetuned.faiss"
export MODEL_PATH="/home/marko/Documents/lauz_hack/scraper/patent-finetuned-model/final"

# Set your OpenAI API key here
export OPENAI_API_KEY="$1"
# Or load from a .env file if you have one

cd backend
python3 api.py
