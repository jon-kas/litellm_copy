#!/bin/bash

# Simple test script for LiteLLM API

LITELLM_URL="http://localhost:4000"
API_KEY="sk-demo-key-12345"

echo "Testing LiteLLM API..."
echo ""

# Test 1: Health check
echo "1. Health Check:"
curl -s "${LITELLM_URL}/health" | jq .
echo ""

# Test 2: List models
echo "2. List Available Models:"
curl -s "${LITELLM_URL}/v1/models" \
  -H "Authorization: Bearer ${API_KEY}" | jq .
echo ""

# Test 3: Chat completion
echo "3. Chat Completion Request:"
curl -s -X POST "${LITELLM_URL}/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${API_KEY}" \
  -d '{
    "model": "gemma-3-27b-it",
    "messages": [
      {"role": "user", "content": "Say hello in 5 words or less"}
    ],
    "max_tokens": 50
  }' | jq .

echo ""
echo "Test complete! Check the database for usage logs."
echo ""
echo "To view usage data, run:"
echo "  docker exec -it litellm_postgres psql -U llmproxy -d litellm -c 'SELECT * FROM \"LiteLLM_SpendLogs\" ORDER BY \"startTime\" DESC LIMIT 5;'"
