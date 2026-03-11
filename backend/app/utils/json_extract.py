import re
import json


def extract_json_from_response(response_text):
    """
    Extracts the first JSON array found in the response text, even if inside a markdown code block.
    Returns the parsed Python object (usually a list of dicts).
    Raises ValueError if no JSON array is found.
    """
    # Try to find a JSON array inside a code block labeled as json
    match = re.search(r"```json\s*(\[[\s\S]*?\])\s*```", response_text)
    if not match:
        # Try without specifying json after ```
        match = re.search(r"```\s*(\[[\s\S]*?\])\s*```", response_text)
    if not match:
        # Fallback: try to find a JSON array anywhere
        match = re.search(r"(\[[\s\S]*?\])", response_text)
    if match:
        json_str = match.group(1)
        return json.loads(json_str)
    else:
        raise ValueError("No JSON array found in response.")
