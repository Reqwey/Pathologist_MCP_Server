import json

class TNMEngine:
    """
    TNM 分期规则引擎 (Rule Engine)
    目前内置：非小细胞肺癌 (NSCLC) - AJCC 8th Edition
    """
    def __init__(self):
        # 定义合法的 T/N/M 值，用于输入校验
        self.valid_values = {
            "Lung": {
                "T": ["TX", "T0", "TIS", "T1MI", "T1A", "T1B", "T1C", "T2A", "T2B", "T3", "T4"],
                "N": ["NX", "N0", "N1", "N2", "N3"],
                "M": ["M0", "M1A", "M1B", "M1C"]
            }
        }
        
        # 定义分期映射表 (Lung Cancer AJCC 8th)
        # 格式: (T, N, M) -> Stage Group
        self.lung_rules = {
            # Occult
            ("TX", "N0", "M0"): "Occult Carcinoma",
            # Stage 0
            ("TIS", "N0", "M0"): "Stage 0",
            # Stage IA
            ("T1MI", "N0", "M0"): "Stage IA1",
            ("T1A", "N0", "M0"): "Stage IA1",
            ("T1B", "N0", "M0"): "Stage IA2",
            ("T1C", "N0", "M0"): "Stage IA3",
            # Stage IB
            ("T2A", "N0", "M0"): "Stage IB",
            # Stage IIA
            ("T2B", "N0", "M0"): "Stage IIA",
            # Stage IIB
            ("T1A", "N1", "M0"): "Stage IIB", ("T1B", "N1", "M0"): "Stage IIB", ("T1C", "N1", "M0"): "Stage IIB",
            ("T2A", "N1", "M0"): "Stage IIB", ("T2B", "N1", "M0"): "Stage IIB",
            ("T3", "N0", "M0"): "Stage IIB",
            # Stage IIIA
            ("T1A", "N2", "M0"): "Stage IIIA", ("T1B", "N2", "M0"): "Stage IIIA", ("T1C", "N2", "M0"): "Stage IIIA",
            ("T2A", "N2", "M0"): "Stage IIIA", ("T2B", "N2", "M0"): "Stage IIIA",
            ("T3", "N1", "M0"): "Stage IIIA",
            ("T4", "N0", "M0"): "Stage IIIA", ("T4", "N1", "M0"): "Stage IIIA",
            # Stage IIIB
            ("T1A", "N3", "M0"): "Stage IIIB", ("T1B", "N3", "M0"): "Stage IIIB", ("T1C", "N3", "M0"): "Stage IIIB",
            ("T2A", "N3", "M0"): "Stage IIIB", ("T2B", "N3", "M0"): "Stage IIIB",
            ("T3", "N2", "M0"): "Stage IIIB",
            ("T4", "N2", "M0"): "Stage IIIB",
            # Stage IIIC
            ("T3", "N3", "M0"): "Stage IIIC",
            ("T4", "N3", "M0"): "Stage IIIC",
            # Stage IV
            ("ANY", "ANY", "M1A"): "Stage IVA",
            ("ANY", "ANY", "M1B"): "Stage IVA",
            ("ANY", "ANY", "M1C"): "Stage IVB"
        }

    def normalize_input(self, val: str) -> str:
        """标准化输入 (去除空格，转大写)"""
        return val.strip().upper()

    def calculate_lung(self, t, n, m):
        """肺癌分期计算逻辑"""
        # 1. 优先处理 M 分期 (M1 直接定为 Stage IV)
        if m in ["M1A", "M1B"]: return "Stage IVA"
        if m == "M1C": return "Stage IVB"
        
        # 2. 查表
        # 尝试精确匹配
        if (t, n, m) in self.lung_rules:
            return self.lung_rules[(t, n, m)]
            
        # 3. 模糊规则处理 (简化版)
        # 这里可以添加更多复杂的 fallback 逻辑
        return "Unknown (Combination not in standard table)"

def calculate_tnm_stage(site: str, t: str, n: str, m: str) -> str:
    """
    Calculate the clinical stage group based on TNM parameters.
    Currently supports: Lung Cancer (NSCLC) - AJCC 8th Edition.
    
    Args:
        site: The primary site of the tumor (e.g., "Lung", "Breast").
        t: Primary Tumor status (e.g., "T1a", "T2", "T3").
        n: Regional Lymph Nodes status (e.g., "N0", "N1").
        m: Distant Metastasis status (e.g., "M0", "M1a").
        
    Returns:
        JSON string containing the calculated Stage Group and protocol info.
    """
    # 1. 标准化输入
    site_key = "Lung" # 默认或映射到 Lung
    if "BREAST" in site.upper(): site_key = "Breast" # 预留接口
    
    engine = TNMEngine()
    t_norm = engine.normalize_input(t)
    n_norm = engine.normalize_input(n)
    m_norm = engine.normalize_input(m)

    # 2. 校验参数合法性 (针对 Lung)
    if site_key == "Lung":
        if t_norm not in engine.valid_values["Lung"]["T"]:
            return json.dumps({"error": f"Invalid T value for Lung: {t}. Expected: {engine.valid_values['Lung']['T']}"})
        if n_norm not in engine.valid_values["Lung"]["N"]:
            return json.dumps({"error": f"Invalid N value for Lung: {n}"})
        if m_norm not in engine.valid_values["Lung"]["M"]:
            return json.dumps({"error": f"Invalid M value for Lung: {m}"})

        # 3. 执行计算
        stage = engine.calculate_lung(t_norm, n_norm, m_norm)
        
        result = {
            "site": "Lung (NSCLC)",
            "input": {"T": t_norm, "N": n_norm, "M": m_norm},
            "stage_group": stage,
            "protocol": "AJCC Cancer Staging Manual, 8th Edition",
            "note": "Calculated by Patho-Logic Neuro-Symbolic Engine"
        }
        return json.dumps(result, ensure_ascii=False, indent=2)

    else:
        return json.dumps({
            "error": "Unsupported site", 
            "message": "Currently only 'Lung' cancer staging is implemented in this demo."
        })