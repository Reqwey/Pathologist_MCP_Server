import pandas as pd
import docx
import re
import os

# === 配置输入文件名 (请确保文件名完全一致) ===
FILE_MORPH = "2026-ICD-O-table-1.docx"
FILE_SITE = "sitetype.icdo3.d20220429.xlsx" # 如果是csv文件，请改为 .csv

# === 配置输出文件名 ===
OUT_MORPH = "db_morphology.csv"
OUT_SITE = "db_site.csv"

def process_morphology():
    """
    解析 Word 文档中的形态学表格
    提取字段: Code, Term, IsReportable, Remarks
    """
    print(f"🔄 正在处理形态学文件: {FILE_MORPH} ...")
    if not os.path.exists(FILE_MORPH):
        print(f"❌ 错误: 找不到文件 {FILE_MORPH}")
        return

    doc = docx.Document(FILE_MORPH)
    data = []
    
    # 遍历文档中所有表格
    for table in doc.tables:
        # 跳过表头 (通常第一行是标题)
        for i, row in enumerate(table.rows):
            # 获取所有单元格文本
            cells = [c.text.strip() for c in row.cells]
            
            # 简单的完整性检查，确保行有足够的数据
            if len(cells) < 3:
                continue

            # 尝试定位 Code 列 (格式如 8000/3)
            # 根据你提供的截图，结构大概是: [ICD-O/Code, Term, Req(Y/N), ..., Remarks]
            # 我们通过正则来找 Code 列
            code_idx = -1
            for idx, txt in enumerate(cells[:2]): # Code 通常在前两列
                if re.match(r'^\d{4}/\d$', txt):
                    code_idx = idx
                    break
            
            if code_idx != -1:
                code = cells[code_idx]
                # Term 通常在 Code 的后一列
                term = cells[code_idx + 1] if len(cells) > code_idx + 1 else ""
                
                # Reportable (Req) 通常在 Term 后一列，找 'Y' 或 'N'
                is_reportable = "Unknown"
                if len(cells) > code_idx + 2:
                    req_text = cells[code_idx + 2].upper()
                    if "Y" in req_text: is_reportable = "Yes"
                    elif "N" in req_text: is_reportable = "No"
                
                # Remarks 通常是最后一列
                remarks = cells[-1] if len(cells) > 3 else ""

                data.append({
                    "code": code,
                    "term": term,
                    "reportable": is_reportable,
                    "remarks": remarks.replace("\n", " ") # 清理换行符
                })

    # 保存数据
    if data:
        df = pd.DataFrame(data)
        # 去重：如果有重复的 Code，保留第一个或根据需要处理
        df.drop_duplicates(subset=['code', 'term'], inplace=True)
        df.to_csv(OUT_MORPH, index=False)
        print(f"✅ 形态学处理完成! 提取了 {len(df)} 条数据 -> {OUT_MORPH}")
        # 打印前几条看看效果
        print(df.head(3))
    else:
        print("⚠️ 警告: 未能从 Word 文档中提取到任何数据，请检查表格格式。")

def process_site():
    """
    解析 Excel/CSV 中的部位表格
    提取字段: Code, Description
    """
    print(f"\n🔄 正在处理部位文件: {FILE_SITE} ...")
    if not os.path.exists(FILE_SITE):
        print(f"❌ 错误: 找不到文件 {FILE_SITE}")
        return

    try:
        if FILE_SITE.endswith('.csv'):
            df = pd.read_csv(FILE_SITE)
        else:
            df = pd.read_excel(FILE_SITE)
    except Exception as e:
        print(f"❌ 读取 Excel 失败: {e}")
        return

    # 根据你的截图，列名可能是 "Site recode" 和 "Site Description"
    # 我们做一个映射，防止列名微小差异
    rename_map = {
        "Site recode": "code",
        "Site Description": "term",
        "Type": "code",          # 备选列名
        "Description": "term"    # 备选列名
    }
    
    # 找到存在的列
    found_cols = [c for c in df.columns if c in rename_map]
    
    if len(found_cols) >= 2:
        # 筛选并重命名
        df = df.rename(columns=rename_map)
        # 只保留 code 和 term 列
        if 'code' in df.columns and 'term' in df.columns:
            df_clean = df[['code', 'term']].dropna().drop_duplicates()
            df_clean.to_csv(OUT_SITE, index=False)
            print(f"✅ 部位处理完成! 提取了 {len(df_clean)} 条数据 -> {OUT_SITE}")
            print(df_clean.head(3))
        else:
             print(f"⚠️ 列名匹配后仍缺失关键列。当前列: {df.columns}")
    else:
        print(f"❌ 无法识别列名。文件包含列: {df.columns.tolist()}")
        print("请手动修改脚本中的 rename_map 变量以匹配你的 Excel 表头。")

if __name__ == "__main__":
    process_morphology()
    process_site()