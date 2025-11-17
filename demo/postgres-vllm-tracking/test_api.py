#!/usr/bin/env python3
"""
Simple test script for LiteLLM API using Python
Requires: pip install openai
"""

import os
from openai import OpenAI

# Configure client to use LiteLLM proxy
client = OpenAI(
    api_key="sk-demo-key-12345",  # Your LiteLLM master key
    base_url="http://localhost:4000/v1"  # LiteLLM proxy URL
)

def test_list_models():
    """Test listing available models"""
    print("=" * 60)
    print("Testing: List Models")
    print("=" * 60)

    models = client.models.list()
    print(f"Available models: {len(models.data)}")
    for model in models.data:
        print(f"  - {model.id}")
    print()

def test_chat_completion():
    """Test chat completion"""
    print("=" * 60)
    print("Testing: Chat Completion")
    print("=" * 60)

    response = client.chat.completions.create(
        model="gemma-3-27b-it",
        messages=[
            {"role": "user", "content": "What is 2+2? Answer in one sentence."}
        ],
        max_tokens=100
    )

    print(f"Model: {response.model}")
    print(f"Completion tokens: {response.usage.completion_tokens}")
    print(f"Prompt tokens: {response.usage.prompt_tokens}")
    print(f"Total tokens: {response.usage.total_tokens}")
    print(f"\nResponse: {response.choices[0].message.content}")
    print()

def test_streaming():
    """Test streaming completion"""
    print("=" * 60)
    print("Testing: Streaming Completion")
    print("=" * 60)

    stream = client.chat.completions.create(
        model="gemma-3-27b-it",
        messages=[
            {"role": "user", "content": "Count from 1 to 5"}
        ],
        max_tokens=50,
        stream=True
    )

    print("Response: ", end="", flush=True)
    for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print("\n")

if __name__ == "__main__":
    print("\nLiteLLM API Test Suite")
    print("=" * 60)

    try:
        test_list_models()
        test_chat_completion()
        test_streaming()

        print("=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)
        print("\nTo view usage data in the database, run:")
        print('  docker exec -it litellm_postgres psql -U llmproxy -d litellm \\')
        print('    -c "SELECT * FROM \\"LiteLLM_SpendLogs\\" ORDER BY \\"startTime\\" DESC LIMIT 5;"')

    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure:")
        print("  1. Docker containers are running: docker-compose ps")
        print("  2. LiteLLM is healthy: curl http://localhost:4000/health")
        print("  3. The master key matches the one in litellm_config.yaml")
