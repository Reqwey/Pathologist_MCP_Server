from mcp.server.fastmcp import FastMCP
import asyncio

# 导入您底层的 BioPython 逻辑函数
from clinvar_search.clinvar_search import get_clinvar_significance
from icd_o_3_search.icd_o_3_search import search_icd_o_code
from pdb_analysis.pdb_analysis import analyze_drug_binding_distance
from pubmed_tool.pubmed_tool import search_pubmed
from tnm_tool.tnm_tool import calculate_tnm_stage

# 初始化 MCP 服务器实例
# FastMCP 会自动处理 JSON-RPC 消息解析、Schema 生成等所有底层协议细节
mcp = FastMCP("Pathology_MCP_Server")

# ==========================================
# 将普通函数注册为 MCP Tools
# FastMCP 会自动解析 Type Hints 和 Docstring 作为工具描述发给大模型
# ==========================================

@mcp.tool()
async def search_clinvar(gene: str, mutation: str) -> str:
    """
    查询 NCBI ClinVar 数据库，获取特定基因突变的临床致病性分类。
    
    Args:
        gene: 标准 HUGO 基因名称，如 'TP53'
        mutation: 蛋白质水平的突变描述，如 'R273H'
    """
    print(f"🛠️ [MCP Tool Called] search_clinvar: {gene} {mutation}")
    # 使用 asyncio.to_thread 确保 BioPython 的同步网络请求不会阻塞服务器
    result = await asyncio.to_thread(get_clinvar_significance, gene, mutation)
    return result

@mcp.tool()
async def search_icd_o(query: str) -> str:
    """
    查询 ICD-O-3 分类系统，获取与输入查询相关的肿瘤学分类信息。
    
    Args:
        query: ICD-O-3 代码或描述关键词，如 'C34.1' 或 'Lung'
    """
    print(f"🛠️ [MCP Tool Called] search_icd_o: {query}")
    result = await asyncio.to_thread(search_icd_o_code, query)
    return result

@mcp.tool()
async def search_pubmed(query: str, max_results: int = 3) -> str:
    """
    搜索 PubMed，获取医学文献摘要。
    
    Args:
        query: 搜索关键词
        max_results: 最大返回结果数
    """
    print(f"🛠️ [MCP Tool Called] search_pubmed: {query}")
    result = await asyncio.to_thread(search_pubmed, query, max_results)
    return result

@mcp.tool()
async def calculate_tnm_stage(site: str, t: str, n: str, m: str) -> str:
    """
    根据 TNM 参数计算临床分期组。
    
    Args:
        site: 肿瘤原发部位，如 'Lung', 'Breast'
        t: 原发肿瘤状态，如 'T1a', 'T2', 'T3'
        n: 区域淋巴结状态，如 'N0', 'N1'
        m: 远处转移状态，如 'M0', 'M1a'
    """
    print(f"🛠️ [MCP Tool Called] calculate_tnm_stage: {site} {t} {n} {m}")
    result = await asyncio.to_thread(calculate_tnm_stage, site, t, n, m)
    return result

@mcp.tool()
async def analyze_pdb(pdb_id: str, mutation_res_num: int, ligand_name: str, chain_id: str = "A") -> str:
    """
    执行结构病理学分析。下载 PDB 文件并计算突变残基与配体的最小原子距离。
    
    Args:
        pdb_id: 4位字符的 PDB ID，如 '2ITX'
        mutation_res_num: 突变位点的残基编号，如 790
        ligand_name: 药物小分子的 3 字符代码，如 'IRE'
        chain_id: 目标蛋白链标识符，默认为 'A'
    """
    print(f"🛠️ [MCP Tool Called] analyze_pdb: {pdb_id}")
    result = await asyncio.to_thread(
        analyze_drug_binding_distance, pdb_id, chain_id, mutation_res_num, ligand_name
    )
    return result

# ==========================================
# 启动 MCP 服务器
# ==========================================
if __name__ == "__main__":
    print("🚀 正在启动 Pathology MCP Server...")
    mcp.run()