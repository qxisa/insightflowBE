import os
import json
from google import genai
from google.genai import types

# Initialize client lazily to allow for env var loading
def get_client():
    api_key = os.getenv("API_KEY")
    if not api_key:
        print("Warning: No API_KEY found in environment variables.")
        return None
    return genai.Client(api_key=api_key)

async def generate_dataset_insight(columns: list, sample_data: list) -> str:
    """
    Generates a text summary of the dataset using Gemini Flash.
    """
    client = get_client()
    if not client:
        return "Backend Error: API Key not configured."

    # Construct prompt
    col_summary = ", ".join([f"{c.get('name')} ({c.get('type')})" for c in columns])
    
    prompt = f"""
    I have a dataset with the following columns: {col_summary}.
    Here is a sample of the first few rows:
    {json.dumps(sample_data)}

    Please provide a brief, high-level executive summary of what this dataset appears to be about. 
    Focus on the nature of the data and 3 potential meaningful insights or trends that might be hidden in it.
    Keep it under 200 words. Format as clean Markdown.
    """

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"AI Error: {e}")
        return "Unable to generate insights at this time."

async def generate_full_report(sample_data: list, selected_columns: list) -> dict:
    """
    Generates a JSON structured report using Gemini Pro.
    """
    client = get_client()
    if not client:
        return {
            "title": "Error",
            "summary": "API Key missing on backend.",
            "keyInsights": [],
            "recommendations": [],
            "markdownContent": ""
        }

    # Filter data for better token usage
    filtered_data = []
    for row in sample_data:
        new_row = {k: row[k] for k in selected_columns if k in row}
        filtered_data.append(new_row)

    prompt = f"""
    Analyze the following dataset focusing specifically on these columns: {", ".join(selected_columns)}.
    Data Sample:
    {json.dumps(filtered_data)}

    Generate a comprehensive report in structured JSON format with the following fields:
    - title: A creative title for the analysis.
    - summary: A paragraph summarizing the findings.
    - keyInsights: An array of strings, each being a distinct insight.
    - recommendations: An array of strings, actionable advice based on data.
    - markdownContent: A full detailed report in Markdown format.

    Return ONLY valid JSON.
    """

    try:
        response = client.models.generate_content(
            model='gemini-2.0-pro-exp-02-05', # Using a high reasoning model
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        return json.loads(response.text)
    except Exception as e:
        print(f"AI Report Error: {e}")
        raise e
