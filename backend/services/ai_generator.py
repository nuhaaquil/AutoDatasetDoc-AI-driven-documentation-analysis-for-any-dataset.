import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv(override=True)

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from environment variables.")
    return genai.Client(api_key=api_key)

def generate_documentation(analysis_data: dict) -> dict:
    """ Generates Markdown documentation given the dataset statistical schema. """
    
    # We will ask the LLM to output a JSON string containing the documentation sections.
    # We use a system prompt to guide the output format.
    system_prompt = '''
You are an expert Data Scientist and AI Assistant. Your task is to analyze statistical metadata about a dataset and generate comprehensive, human-readable documentation.
Return your response ONLY as a valid JSON object with the following keys:
- "summary": A markdown string describing the dataset, its likely purpose, and key patterns based on the metrics.
- "column_docs": A list of objects, each with "name" (column name), "meaning" (inferred meaning/description), "type" (categorical/numerical/datetime), and "notes" (e.g. noting missing values or skewness).
- "bias_and_quality": A markdown string identifying potential biases, imbalanced classes, skewed distributions, or data quality warnings.
- "use_cases": A markdown string suggesting 2-3 potential machine learning use cases for this dataset.
'''

    # Ensure the input fits within context limits by summarizing if needed.
    schema_json = json.dumps(analysis_data, default=str)
    
    user_prompt = f"Here is the dataset schema and metadata:\n\n{schema_json}\n\nPlease generate the documentation."

    try:
        client = get_client()
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[system_prompt + "\n\n" + user_prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.7,
            ),
        )
        
        result_content = response.text
        return json.loads(result_content)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise ValueError(f"Failed to generate documentation via AI: {str(e)}")
