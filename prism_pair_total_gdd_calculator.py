import math
# 导入几何计算和材料计算的核心函数
from prism_pair_AB_calculator import calculate_prism_AB
from nsf11_dispersion_calculator import calculate_nsf11_dispersion

def calculate_prism_pair_total_gdd(
    # 文件1参数（棱镜几何）
    R: float, H: float, a: float, unit_geo: str = "mm",
    # 文件2参数（材料与波长）
    lambda_nm: float = 920,
    B1: float = 1.737596950, B2: float = 0.313747346, B3: float = 1.898781010,
    C1: float = 0.013188707, C2: float = 0.0623068142, C3: float = 155.23629000
) -> dict:
    """
    基于指定文档整合文件1和文件2的算法，计算棱镜对的总群延迟色散（GDD）
    文档1：Fork et al. OPTICS LETTERS / Vol. 9, No. 5 / May 1984
    文档2：Shaked et al. Int J Exp Spectroscopic Tech 2016, 1:2
    
    核心公式（ijest-1-007(prism pair).pdf近似式）：
        GDD ≈ (2Bω/c)·d²n/dω² - (4Aω/c)·(dn/dω)²
    其中：
        A/B来自文件1，dn/dω/d²n/dω²来自文件2，ω=2πc/λ（角频率）
    """
    # 1. 调用文件1：计算棱镜对参数A、B
    ab_result = calculate_prism_AB(R=R, H=H, a=a, unit=unit_geo)
    A = float(ab_result["计算结果"]["参数A（棱镜间距关联）"].split(unit_geo)[0])  # 提取A数值（单位：mm）
    B = float(ab_result["计算结果"]["参数B（棱镜内传播距离）"].split(unit_geo)[0])  # 提取B数值（单位：mm）
    
    # 2. 调用文件2：计算NSF11玻璃的材料色散参数
    dispersion_result = calculate_nsf11_dispersion(
        lambda_nm=lambda_nm, B1=B1, B2=B2, B3=B3, C1=C1, C2=C2, C3=C3
    )
    dn_domega_fs = float(dispersion_result["材料色散结果（时间单位：fs/fs²）"]["一阶角频率色散dn/dω"].split(" ")[0])
    d2n_domega2_fs2 = float(dispersion_result["材料色散结果（时间单位：fs/fs²）"]["二阶角频率色散d²n/dω²"].split(" ")[0])
    lambda_um = lambda_nm / 1000  # 波长（μm）
    c = 3e14  # 光速（μm/s）

    # 3. 计算角频率ω（ω=2πc/λ，文档1/2隐含关系）
    omega_rad_s = (2 * math.pi * c) / lambda_um  # 单位：rad/s

    # 4. 单位统一：A/B（mm）→ μm（匹配c的单位μm/s）
    A_um = A * 1000  # 1mm=1000μm
    B_um = B * 1000

    # 5. 代入2016年论文GDD公式计算总色散
    # 公式项1：材料色散贡献（正GDD）
    term1 = (2 * B_um * omega_rad_s / c) * d2n_domega2_fs2
    # 公式项2：几何色散贡献（负GDD，主导项）
    term2 = (4 * A_um * omega_rad_s / c) * (dn_domega_fs ** 2)
    total_gdd = term1 - term2  # 总GDD（单位：fs²/rad²）

    return {
        "输入参数汇总": {
            "棱镜几何参数（文件1）": f"R={R}{unit_geo}, H={H}{unit_geo}, a={a}{unit_geo}",
            "材料与波长参数（文件2）": f"波长={lambda_nm}nm, NSF11 Sellmeier系数：B=[{B1},{B2},{B3}], C=[{C1},{C2},{C3}]μm²"
        },
        "中间计算结果": {
            "棱镜对参数A/B（文件1输出）": f"A={A:.2f}{unit_geo}（{A_um:.0f}μm）, B={B:.2f}{unit_geo}（{B_um:.0f}μm）",
            "角频率ω": f"{omega_rad_s:.2e} rad/s",
            "材料色散参数（文件2输出）": f"dn/dω={dn_domega_fs:.6f}fs/rad, d²n/dω²={d2n_domega2_fs2:.6f}fs²/rad²"
        },
        "核心结果：棱镜对总GDD": {
            "材料色散贡献项（term1）": f"{term1:.6f} fs²/rad²",
            "几何色散贡献项（term2）": f"{term2:.6f} fs²/rad²",
            "总群延迟色散（GDD=term1-term2）": f"{total_gdd:.6f} fs²/rad²"
        },
        "文档依据": {
            1: "ijest-1-007(prism pair).pdf：总GDD公式（GDD≈term1-term2），A/B定义，Sellmeier公式",
            2: "1984_Fork_OPtLett.pdf：高阶色散导数逻辑（支撑d²n/dω²计算）",
            3: "算法整合：文件1提供A/B，文件2提供材料色散，共同代入2016年论文GDD公式"
        }
    }


# ---------------------- 测试（整合历史对话参数） ----------------------
if __name__ == "__main__":
    # 测试参数：
    # 几何参数（文件1）：R=250mm（25cm），H=6mm，a=20mm
    # 材料/波长（文件2）：默认920nm，NSF11默认Sellmeier系数
    test_gdd_result = calculate_prism_pair_total_gdd(
        R=400, H=5, a=15, unit_geo="mm",
        lambda_nm=920
    )
    
    print("="*100)
    print("棱镜对总群延迟色散（GDD）计算结果（文件3：prism_pair_total_gdd_calculator.py）")
    print("="*100)
    for key, val in test_gdd_result["输入参数汇总"].items():
        print(f"  {key}: {val}")
    print("\n【中间计算结果】")
    for key, val in test_gdd_result["中间计算结果"].items():
        print(f"  {key}: {val}")
    print("\n【核心GDD结果】")
    for key, val in test_gdd_result["核心结果：棱镜对总GDD"].items():
        print(f"  {key}: {val}")
    print("\n【文档依据】")
    for idx, basis in test_gdd_result["文档依据"].items():
        print(f"  {idx}. {basis}")
    print("="*100)