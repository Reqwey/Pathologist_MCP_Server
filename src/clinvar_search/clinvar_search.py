from Bio import Entrez
import xml.etree.ElementTree as ET

# ---------------------------------------------------------
# 1. 配置信息 (必须填写邮箱，这是 NCBI 的规定)
# ---------------------------------------------------------
Entrez.email = "pathology_agent_demo@example.com" 

# ---------------------------------------------------------
# 2. 定义工具函数：这是 Agent 的 "双手"
# ---------------------------------------------------------
def get_clinvar_significance(gene: str, mutation: str):
    """
    工具描述：查询 ClinVar 数据库，获取特定基因突变的临床致病性评级。
    输入：gene (如 TP53), mutation (如 R273H)
    输出：包含致病性评级和最后审查日期的结构化文本。
    """
    print(f"🤖 [Agent Tool] 正在检索 ClinVar: {gene} {mutation} ...")
    
    # 构造查询语句，精确匹配基因和变异
    # 注意：实际生产中可能需要更复杂的正则来处理不同格式的突变写法
    query = f"{gene}[Gene Name] AND {mutation}[Protein Change] AND human[Organism]"
    
    try:
        # A. 搜索 ID (ESearch)
        # 使用 BioPython 向 NCBI 发送搜索请求
        search_handle = Entrez.esearch(db="clinvar", term=query, retmax=5)
        search_results = Entrez.read(search_handle)
        search_handle.close()
        
        id_list = []
        if isinstance(search_results, dict) and "IdList" in search_results:
            id_list = search_results["IdList"]
        else:
            return f"❌ 未在 ClinVar 中找到关于 {gene} {mutation} 的记录。请检查拼写或尝试其他命名格式。"

        # B. 获取详细信息 (EFetch)
        # 获取搜索到的第一个 ID 的详细报告 (通常是最相关的)
        # clinvar 结果通常是 XML 格式
        uid = id_list[0]
        fetch_handle = Entrez.efetch(db="clinvar", id=uid, rettype="vcv", retmode="xml")
        xml_data = fetch_handle.read()
        fetch_handle.close()

        # C. 解析 XML (数据清洗)
        # 大模型不喜欢冗长的 XML，我们需要提取核心信息
        # 这里使用 Python 标准库解析 XML 字符串
        return parse_clinvar_xml(xml_data, gene, mutation)

    except Exception as e:
        return f"⚠️ 工具执行出错: {str(e)}"

# ---------------------------------------------------------
# 3. 辅助函数：将复杂的 XML 转化为大模型易读的摘要
# ---------------------------------------------------------
def parse_clinvar_xml(xml_string, gene, mutation):
    """
    解析 ClinVar 的 XML 返回，提取：致病性、审查状态、最后评估日期。
    """
    root = ET.fromstring(xml_string)
    
    # 这里的路径是基于 ClinVar XML 结构的简略版查找
    # 目标是找到 GermlineClassification (胚系分类) 或 ClinicalSignificance
    try:
        # 尝试提取致病性描述
        description = "Unknown"
        review_status = "Unknown"
        last_evaluated = "Unknown"
        
        # 遍历 XML 寻找 Classifications 节点
        # 注意：实际 XML 结构很深，这里做简化处理以演示逻辑
        for classification in root.iter('GermlineClassification'):
            for desc in classification.findall('Description'):
                description = desc.text
            
            for review in classification.findall('ReviewStatus'):
                review_status = review.text
                
            last_evaluated = classification.attrib.get('DateLastEvaluated', 'N/A')
            break # 找到第一个主要分类即停止

        # 构造给大模型看的自然语言摘要
        summary = (
            f"✅ **检索成功**\n"
            f"- **基因/突变**: {gene} {mutation}\n"
            f"- **临床意义 (Clinical Significance)**: {description}\n"
            f"- **审查状态**: {review_status}\n"
            f"- **最后评估日期**: {last_evaluated}\n"
            f"- **数据来源**: NCBI ClinVar"
        )
        return summary

    except Exception as e:
        return f"解析 XML 数据时发生错误，但记录存在。"