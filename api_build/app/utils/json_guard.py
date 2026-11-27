import json

def safe_json_parse(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "error": "Invalid LLM output",
            "raw_output": text
        }
