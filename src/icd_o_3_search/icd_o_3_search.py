import pandas as pd
import difflib
import json
import os

def search_icd_o_code(query: str) -> str:
    """
    Search specifically for ICD-O-3 pathology codes. 
    Can search by code (e.g., '8500/3', 'C50') or by description (e.g., 'Carcinoma', 'Breast').
    Returns matched Topography (Site) and Morphology (Histology) codes.
    """
    query = query.strip()
    results = {
        "query": query,
        "morphology_matches": [],
        "site_matches": []
    }

    # --- 1. 形态学查询 (Morphology) ---
    if os.path.exists("db_morphology.csv"):
        df = pd.read_csv("db_morphology.csv").fillna("")
        # A. 如果 Query 看起来像代码 (数字开头)
        if query[0].isdigit():
            # 精确或前缀匹配代码
            matches = df[df['code'].str.startswith(query, na=False)]
        else:
            # B. 文本模糊搜索
            # 先找包含该关键词的
            matches = df[df['term'].str.contains(query, case=False, na=False)]
            
            # 如果结果太少，尝试 difflib 模糊匹配 (针对拼写错误)
            if len(matches) < 1:
                all_terms = df['term'].astype(str).tolist()
                close_matches = difflib.get_close_matches(query, all_terms, n=5, cutoff=0.5)
                matches = df[df['term'].isin(close_matches)]

        # 格式化前 5 条结果
        for _, row in matches.head(5).iterrows():
            results["morphology_matches"].append({
                "code": row['code'],
                "term": row['term'],
                "reportable": row.get('reportable', 'Unknown'),
                "remarks": row.get('remarks', '')
            })

    # --- 2. 部位查询 (Site) ---
    if os.path.exists("db_site.csv"):
        df = pd.read_csv("db_site.csv").fillna("")
        # A. 代码匹配 (C开头)
        if query.upper().startswith('C'):
            matches = df[df['code'].str.contains(query, case=False, na=False)]
        else:
            # B. 文本匹配
            matches = df[df['term'].str.contains(query, case=False, na=False)]
            
            if len(matches) < 1:
                all_terms = df['term'].astype(str).tolist()
                close_matches = difflib.get_close_matches(query, all_terms, n=5, cutoff=0.5)
                matches = df[df['term'].isin(close_matches)]

        # 格式化前 5 条结果
        for _, row in matches.head(5).iterrows():
            results["site_matches"].append({
                "code": row['code'],
                "term": row['term']
            })

    # 如果什么都没查到
    if not results["morphology_matches"] and not results["site_matches"]:
        return json.dumps({
            "status": "no_match", 
            "message": f"No ICD-O-3 codes found for '{query}'. Try a different term."
        })

    return json.dumps(results, ensure_ascii=False, indent=2)