import math

def calculate_prism_AB(R: float, H: float, a: float, unit: str = "mm") -> dict:
    """
    计算棱镜对的参数A和B（Shaked et al. Int J Exp Spectroscopic Tech 2016, 1:2(prism pair paper)核心定义）
    
    参数：
        R: 两棱镜间距（对应prism pair paper中的"segment AB"，单位需与H、a一致）
        H: 棱镜插入光束的深度（对应prism pair paper中的"segment BC"，单位需与R、a一致）
        a: 等边棱镜的边长（prism pair paper中默认讨论等边棱镜，顶角α=60°）
        unit: 输入参数的单位（默认"mm"，需确保所有参数单位统一）
    
    返回：
        包含A、B结果及文档依据的字典
    """
    # 输入合法性校验（物理意义要求参数为正数）
    if R <= 0 or H <= 0 or a <= 0:
        raise ValueError("R、H、a必须为正数，符合prism pair paper中棱镜对几何参数的物理定义")
    
    # ---------------------- 计算参数A（prism pair paper核心定义） ----------------------
    # prism pair paper明确："A≈R（R为两棱镜间距），典型应用中R≫H（如R~10-50cm，H~10mm），此时A=R"
    # 判定阈值：R/H > 10（符合prism pair paper中典型数值比例，如250mm/6mm≈41>10）
    if R / H > 10:
        A = R
        A_basis = f"ijest-1-007(prism pair).pdf：因R≫H（R/H={R/H:.1f}>10），符合A≈R的近似条件，故A=R={A}{unit}"
    else:
        A = R
        A_basis = f"ijest-1-007(prism pair).pdf：R/H={R/H:.1f}未满足R≫H（R/H>10），仍暂取A=R={A}{unit}（文档未提供其他计算方式）"
    
    # ---------------------- 计算参数B（prism pair paper几何关系） ----------------------
    # prism pair paper"最小偏向角"章节：等边棱镜（α=60°），光线平行底边，B = a / cos(α/2)（α/2=30°，cos(30°)=√3/2≈0.8660）
    alpha_half_rad = math.radians(30)  # 30°转换为弧度
    B = a / math.cos(alpha_half_rad)
    B_basis = f"ijest-1-007(prism pair).pdf：等边棱镜（α=60°）最小偏向角下，B=a/cos(30°)；代入a={a}{unit}，得B≈{B:.2f}{unit}"
    
    return {
        "输入参数": {
            "两棱镜间距R": f"{R}{unit}",
            "棱镜插入深度H": f"{H}{unit}",
            "等边棱镜边长a": f"{a}{unit}"
        },
        "计算结果": {
            "参数A（棱镜间距关联）": f"{A:.2f}{unit}",
            "参数B（棱镜内传播距离）": f"{B:.2f}{unit}"
        },
        "文档依据": {
            "A的计算依据": A_basis,
            "B的计算依据": B_basis
        }
    }


# ---------------------- 测试（基于历史对话参数） ----------------------
if __name__ == "__main__":
    # 测试参数：R=25cm=250mm，H=6mm，a=20mm（统一单位为mm）
    test_result = calculate_prism_AB(R=250, H=6, a=20, unit="mm")
    
    print("="*80)
    print("棱镜对A、B参数计算结果（文件1：prism_pair_AB_calculator.py）")
    print("="*80)
    for key, val in test_result["输入参数"].items():
        print(f"  {key}: {val}")
    print("\n【计算结果】")
    for key, val in test_result["计算结果"].items():
        print(f"  {key}: {val}")
    print("\n【文档依据】")
    for key, val in test_result["文档依据"].items():
        print(f"  {key}: {val}")
    print("="*80)