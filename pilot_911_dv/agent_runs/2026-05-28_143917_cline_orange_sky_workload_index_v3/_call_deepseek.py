#!/usr/bin/env python3
"""Send methodology prompt to DeepSeek V4 Pro via OpenRouter and save response."""
import json, os, sys, urllib.request

API_KEY = os.environ.get("OpenrouterAPI") or os.environ.get("OPENROUTER_API_KEY")
if not API_KEY:
    # Try reading from .env file
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
    if os.path.exists(env_path):
        for line in open(env_path):
            line = line.strip()
            if line.startswith("sk-or-"):
                API_KEY = line
                break
if not API_KEY:
    sys.exit("ERROR: No OpenRouter API key found")

# Read the prompt
prompt_path = os.path.join(os.path.dirname(__file__), "deepseek_methodology_prompt.md")
with open(prompt_path, "r", encoding="utf-8") as f:
    prompt_text = f.read()

# Extract just the task-relevant portion (skip header metadata)
# The prompt is already well-structured; send the full content after the YAML-like header
lines = prompt_text.split("\n")
# Find where the actual task starts (after the header and "## Task" section)
task_start = 0
for i, line in enumerate(lines):
    if line.strip().startswith("## Task"):
        task_start = i
        break
system_prompt = lines[task_start:]
system_text = "\n".join(system_prompt)

req_body = {
    "model": "deepseek/deepseek-v4-pro",
    "messages": [
        {
            "role": "system",
            "content": "You are a quantitative methods advisor for a public-safety research pilot. Provide complete, algebraically precise specifications. Use exact formulas. Be explicit about edge cases. Return a structured response with clear section headers."
        },
        {
            "role": "user",
            "content": system_text
        }
    ],
    "temperature": 0.2,
    "max_tokens": 8000,
    "provider": {
        "order": ["DeepSeek"],
        "allow_fallbacks": False
    }
}

data = json.dumps(req_body).encode("utf-8")
req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=data,
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/pilot_911_dv",
        "X-Title": "pilot_911_dv_orange_sky_workload_index_v3"
    },
    method="POST"
)

print("Sending methodology prompt to DeepSeek V4 Pro via OpenRouter...")
print(f"Prompt length: {len(system_text)} chars")
sys.stdout.flush()

try:
    with urllib.request.urlopen(req, timeout=300) as resp:
        result = json.loads(resp.read().decode("utf-8"))
except Exception as e:
    sys.exit(f"API call failed: {e}")

if "error" in result:
    sys.exit(f"API error: {json.dumps(result['error'], indent=2)}")

choices = result.get("choices", [])
if not choices:
    sys.exit(f"No choices in response: {json.dumps(result, indent=2)[:500]}")

response_text = choices[0].get("message", {}).get("content", "")
if not response_text:
    sys.exit(f"Empty response content. Full response keys: {list(result.keys())}")

# Save response
response_path = os.path.join(os.path.dirname(__file__), "deepseek_methodology_response.md")
with open(response_path, "w", encoding="utf-8") as f:
    f.write("# DeepSeek V4 Pro Methodology Response\n\n")
    f.write(f"**Model:** {result.get('model', 'unknown')}\n")
    f.write(f"**Provider:** {result.get('provider', 'unknown')}\n")
    f.write(f"**Tokens used:** {result.get('usage', {})}\n\n")
    f.write("---\n\n")
    f.write(response_text)

print(f"Response saved to {response_path}")
print(f"Response length: {len(response_text)} chars")