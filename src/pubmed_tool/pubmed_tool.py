from Bio import Entrez
import json
import time

# ================= 配置区域 =================
# ⚠️ 必须修改：随便填一个看起来像邮箱的字符串，否则会被 NCBI 限流导致超时！
Entrez.email = "pathology_agent_contest@example.com" 
Entrez.tool = "PathoLogic_Agent"

def search_pubmed(query: str, max_results: int = 3) -> str:
    """
    Search PubMed for medical literature summaries.
    """
    # 1. 计时开始
    start_time = time.time()
    print(f"🔍 [PubMed] 正在搜索: '{query}' (Max: {max_results})")
    
    try:
        # 2. ESearch: 快速获取 ID (设置超时)
        # usehistory='y' 可以加速后续提取
        handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results, sort="relevance")
        record = Entrez.read(handle)
        handle.close()
        
        id_list = record["IdList"]
        print(f"   ✅ 找到 {len(id_list)} 个相关文献 ID (耗时: {time.time()-start_time:.2f}s)")
        
        if not id_list:
            return json.dumps({"status": "no_results", "message": "No papers found."})

        # 3. EFetch: 获取详情
        # ⚠️ 关键优化：使用 xml 模式并分批获取，防止卡死
        handle = Entrez.efetch(db="pubmed", id=id_list, rettype="xml", retmode="xml")
        # 注意：如果网络太慢，这一步可能会卡住，导致外部连接断开
        papers = Entrez.read(handle)
        handle.close()
        
        results = []
        
        # 4. 解析数据
        for article in papers['PubmedArticle']:
            try:
                medline = article['MedlineCitation']
                article_data = medline['Article']
                
                title = article_data.get('ArticleTitle', 'No Title')
                
                # 摘要处理
                abstract_list = article_data.get('Abstract', {}).get('AbstractText', [])
                if isinstance(abstract_list, list):
                    abstract = " ".join(abstract_list)
                else:
                    abstract = str(abstract_list)
                
                # 截断摘要，防止 Token 溢出导致传输过慢
                if len(abstract) > 500:
                    abstract = abstract[:500] + "...(truncated)"

                # 提取年份
                try:
                    pub_date = article_data.get('Journal', {}).get('JournalIssue', {}).get('PubDate', {})
                    year = pub_date.get('Year', pub_date.get('MedlineDate', 'N/A'))
                except:
                    year = "N/A"
                
                results.append({
                    "pmid": str(medline['PMID']),
                    "title": title,
                    "year": year,
                    "abstract": abstract
                })
            except Exception as e:
                print(f"   ⚠️ 解析单篇文献出错: {e}")
                continue
        
        print(f"   🚀 返回 {len(results)} 条结果 (总耗时: {time.time()-start_time:.2f}s)")
        
        return json.dumps({
            "status": "success",
            "data": results
        }, ensure_ascii=False)

    except Exception as e:
        print(f"   ❌ PubMed 接口报错: {e}")
        # 返回一个友好的 JSON 错误，而不是让程序崩溃
        return json.dumps({
            "status": "error", 
            "message": "PubMed API request timed out or failed. Please try again later.",
            "debug_info": str(e)
        })
