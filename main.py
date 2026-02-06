import pandas as pd
import json
from scraper import scrape_all_articles
from analyzer import enrich_article_data, analyze_global_gaps, client

EXCEL_FILE = "zipboard_catalog.xlsx"
REPORT_FILE = "gap_analysis_report.xlsx"

def run_workflow():
    # --- STEP 1: SCRAPE ---
    print("--- STEP 1: Fetching Articles ---")
    articles = scrape_all_articles()
    
    if not articles:
        print("❌ No articles found. Exiting.")
        return

    # --- STEP 2: ENRICH (Fill missing Excel columns) ---
    print(f"--- STEP 2: Enriching {len(articles)} Articles with AI (Topics/Gaps) ---")
    
    enriched_data = []
    batch_size = 10
    
    # Process in batches to respect API limits
    for i in range(0, len(articles), batch_size):
        batch = articles[i:i+batch_size]
        print(f"   Processing batch {i} to {i+batch_size}...")
        
        # Call AI to get Topics/Gaps for this batch
        ai_results = enrich_article_data(batch)
        
        # Merge AI results back into original article dicts
        result_map = {r['Article ID']: r for r in ai_results}
        for art in batch:
            res = result_map.get(art['Article ID'], {})
            art['Topics Covered'] = res.get('Topics', 'General')
            art['Gaps Identified'] = res.get('Gaps', 'None detected')
            # Remove snippet before saving to keep excel clean
            if 'Text Snippet' in art: del art['Text Snippet']
            enriched_data.append(art)

    # --- STEP 3: SAVE CATALOG ---
    df_catalog = pd.DataFrame(enriched_data)
    cols = ["Article ID", "Article Title", "Category", "URL", "Last Updated", "Topics Covered", "Content Type", "Word Count", "Has Screenshots", "Gaps Identified"]
    # Ensure all columns exist
    for c in cols:
        if c not in df_catalog.columns: df_catalog[c] = ""
    
    df_catalog = df_catalog[cols]
    df_catalog.to_excel(EXCEL_FILE, index=False)
    print(f"✅ Saved Catalog to {EXCEL_FILE}")

    # --- STEP 4: GLOBAL GAP REPORT ---
    print("--- STEP 4: Running Global Gap Analysis ---")
    global_gaps = analyze_global_gaps(articles) # We pass original list (titles are enough)
    
    if global_gaps:
        df_report = pd.DataFrame(global_gaps)
        df_report.to_excel(REPORT_FILE, index=False)
        print(f"✅ Saved Report to {REPORT_FILE}")
    else:
        print("⚠️ No gaps returned from AI.")

if __name__ == "__main__":
    run_workflow()