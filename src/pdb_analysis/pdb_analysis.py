from Bio.PDB.PDBList import PDBList
from Bio.PDB.PDBParser import PDBParser

# ---------------------------------------------------------
# 定义工具函数：结构分析器
# ---------------------------------------------------------
def analyze_drug_binding_distance(pdb_id: str, chain_id: str, mutation_res_num: int, ligand_name: str):
    """
    工具描述：下载 PDB 文件，计算突变氨基酸与药物分子之间的最短距离。
    输入：
        pdb_id: PDB 编号 (如 '2ITX' 是 EGFR 结合吉非替尼的结构)
        chain_id: 蛋白链 ID (通常是 'A')
        mutation_res_num: 突变位点的序列号 (如 790)
        ligand_name: 药物在 PDB 中的代号 (如 'IRE' 代表吉非替尼)
    输出：
        距离分析报告 (Markdown 格式)
    """
    print(f"🤖 [Agent Tool] 正在分析结构 {pdb_id}，计算残基 {mutation_res_num} 与药物 {ligand_name} 的距离...")
    
    try:
        # 1. 下载 PDB 文件
        pdbl = PDBList()
        # pdir='.' 表示下载到当前目录，file_format='pdb' 下载旧版 pdb 格式兼容性好
        filename = pdbl.retrieve_pdb_file(pdb_id, pdir='.', file_format='pdb', overwrite=False)
        
        # 2. 解析结构
        parser = PDBParser(QUIET=True) # QUIET=True 抑制警告信息
        structure = parser.get_structure(pdb_id, filename)
        if structure is None:
            return f"❌ 错误：无法解析结构文件 {filename}。"
        model = structure[0] # 通常取第一个模型
        
        # 3. 获取目标链和突变残基
        if chain_id not in model:
            return f"❌ 错误：链 {chain_id} 不存在于结构中。"
        
        chain = model[chain_id]
        
        # PDB 的残基编号可能不连续，需使用 id 获取
        # BioPython 中 residue id 是一个 tuple: (' ', 790, ' ')
        try:
            target_residue = chain[(' ', mutation_res_num, ' ')]
        except KeyError:
            return f"❌ 错误：在链 {chain_id} 上未找到编号为 {mutation_res_num} 的残基。"

        # 4. 寻找药物分子 (Ligand) 并计算最小距离
        min_distance = float('inf')
        target_ligand = None
        
        # 遍历所有残基寻找药物（药物通常被标记为 HETATM）
        for residue in model.get_residues():
            # 移除残基名称中的可能空格
            res_name_clean = residue.resname.strip()
            
            if res_name_clean == ligand_name:
                target_ligand = residue
                
                # 计算距离：暴力遍历原子对 (这是最简单的算法)
                # 实际计算量很小，因为只有几百个原子
                for atom_m in target_residue:     # 突变残基的原子
                    for atom_d in target_ligand:        # 药物分子的原子
                        # BioPython 重载了减号运算符，直接返回欧氏距离
                        distance = atom_m - atom_d
                        if distance < min_distance:
                            min_distance = distance
        
        if min_distance == float('inf'):
            return f"❌ 未在结构中找到药物分子: {ligand_name}"

        # 5. 生成给 Agent 的解释
        # 阈值判断：一般认为 < 5 埃 (Angstroms) 存在相互作用/直接接触
        interaction_status = "直接接触 (In Pocket)" if min_distance < 5.0 else "远距离 (Distant)"
        
        report = (
            f"✅ **结构分析完成**\n"
            f"- **PDB ID**: {pdb_id}\n"
            f"- **分析对象**: 残基 {chain_id}:{mutation_res_num} vs 药物 {ligand_name}\n"
            f"- **最短原子距离**: {min_distance:.2f} Å (埃)\n"
            f"- **空间关系判定**: **{interaction_status}**\n"
            f"- **病理学意义**: "
        )
        
        if min_distance < 5.0:
            report += "该突变位点位于药物结合口袋内。突变可能改变口袋形状，导致药物无法结合（产生耐药性），或增强结合（如敏感突变）。"
        else:
            report += "该突变位点距离药物较远，通过变构效应影响药物活性的可能性较小，或该结构未显示结合态。"
            
        return report

    except Exception as e:
        return f"⚠️ 结构分析出错: {str(e)}"
