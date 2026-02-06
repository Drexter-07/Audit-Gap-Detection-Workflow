import os
import json
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

# Initialize Client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) 

def enrich_article_data(articles_batch):
    """
    Takes a batch of articles (list of dicts) and asks LLM to generate 
    'Topics Covered' and 'Gaps Identified' for the Excel sheet.
    """
    if not client: return articles_batch

    # Create a lightweight prompt for the batch
    prompt_items = []
    for art in articles_batch:
        prompt_items.append(f"ID: {art['Article ID']} | Title: {art['Article Title']} | Text: {art.get('Text Snippet', '')}...")

    prompt = f"""
    You are a Technical Writer. Analyze these zipBoard help articles.
    
    INPUT:
    {json.dumps(prompt_items)}
    
    TASK:
    For each article, generate:
    1. 'Topics Covered': 3-5 comma-separated keywords.
    2. 'Gaps Identified': One specific thing missing from this article (e.g. "Missing error codes", "Needs video", "None").
    
    OUTPUT:
    Return strictly a JSON list of objects: [{{"Article ID": "...", "Topics": "...", "Gaps": "..."}}]
    """

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(completion.choices[0].message.content).get('articles', [])
    except Exception as e:
        print(f"⚠️ Batch enrichment failed: {e}")
        return []

def analyze_global_gaps(articles_list):
    """
    Analyzes the ENTIRE library to find the 5 Big Strategic Gaps for the report.
    """
    print("🧠 Running Global Gap Analysis (LLM)...")
    
    titles = [a['Article Title'] for a in articles_list]
    categories = list(set([a['Category'] for a in articles_list]))
    
    prompt = f"""
    You are a Product Manager auditing zipBoard's documentation.
    
    CONTEXT:
    Categories: {categories}
    Article Titles: {titles[:100]} 
    
    TASK:
    Identify at least 5 CRITICAL content gaps where entire guides are missing.
    Focus on: Advanced API usage, Enterprise SSO configurations, and Troubleshooting Integration Errors (JIRA/Slack).
    
    OUTPUT:
    Return valid JSON: {{ "gaps": [ {{ "Gap ID": "GAP-001", "Category": "...", "Gap Description": "...", "Priority": "...", "Suggested Article Title": "...", "Rationale": "..." }} ] }}
    """

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        data = json.loads(completion.choices[0].message.content)
        return data.get('gaps', [])
    except Exception as e:
        print(f"⚠️ Global analysis failed: {e}")
        return []