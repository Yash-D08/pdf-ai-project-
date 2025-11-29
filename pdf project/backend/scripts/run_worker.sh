#!/bin/bash
# Script to run RQ worker locally

export REDIS_URL=${REDIS_URL:-redis://localhost:6379/0}
export STORAGE_PATH=${STORAGE_PATH:-./storage}
export OPENAI_API_KEY=${OPENAI_API_KEY:-}
export ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY:-}

rq worker --url "$REDIS_URL" pdf_processing

