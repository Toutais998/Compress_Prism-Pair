import math

def calculate_nsf11_dispersion(
    lambda_nm: float = 920,  # 输入波长，默认920nm（近红外常用，需转μm）
    B1: float = 1.737596950, B2: float = 0.313747346, B3: float = 1.898781010,
    C1: float = 0.013188707, C2: float = 0.0623068142, C3: float = 155.23629000
) -> dict:
    """
    基于指定文档计算NSF11玻璃的材料色散参数（dn/dω、d²n/dω²，时间单位：fs/fs²）
    
    参数：
        lambda_nm: 入射光波长（单位：nm）
        B1/B2/B3: NSF11玻璃的Sellmeier系数B（文档2要求用于计算n(λ)）
        C1/C2/C3: NSF11玻璃的Sellmeier系数C（单位：μm²，文档2要求与λ单位匹配）
    """
    # 1. 单位转换：nm→μm（匹配C的单位μm²，文档2隐含单位一致性要求）
    lambda_um = lambda_nm / 1000
    lambda_sq_um2 = lambda_um ** 2
    c = 3e14  # 真空中光速（单位：μm/s，匹配λ_um的单位）

    # 2. 用Sellmeier公式计算折射率n(λ)（文档2明确要求：n²=1+ΣBiλ²/(λ²-Ci)）
    term1 = (B1 * lambda_sq_um2) / (lambda_sq_um2 - C1)
    term2 = (B2 * lambda_sq_um2) / (lambda_sq_um2 - C2)
    term3 = (B3 * lambda_sq_um2) / (lambda_sq_um2 - C3)
    n_sq = 1 + term1 + term2 + term3
    n = math.sqrt(n_sq)

    # 3. 计算一阶波长色散dn/dλ（文档2链式法则基础：对Sellmeier公式求导）
    dn_dlambda_term1 = (-B1 * C1 * lambda_um) / ((lambda_sq_um2 - C1) ** 2)
    dn_dlambda_term2 = (-B2 * C2 * lambda_um) / ((lambda_sq_um2 - C2) ** 2)
    dn_dlambda_term3 = (-B3 * C3 * lambda_um) / ((lambda_sq_um2 - C3) ** 2)
    dn_dlambda_sum = dn_dlambda_term1 + dn_dlambda_term2 + dn_dlambda_term3
    dn_dlambda = dn_dlambda_sum / n  # 单位：μm⁻¹

    # 4. 计算二阶波长色散d²n/dλ²（文档1公式6高阶导数逻辑：商的导数法则）
    d_sum_term1 = (B1 * C1 * (3 * lambda_sq_um2 + C1)) / ((lambda_sq_um2 - C1) ** 3)
    d_sum_term2 = (B2 * C2 * (3 * lambda_sq_um2 + C2)) / ((lambda_sq_um2 - C2) ** 3)
    d_sum_term3 = (B3 * C3 * (3 * lambda_sq_um2 + C3)) / ((lambda_sq_um2 - C3) ** 3)
    d_sum_dlambda = d_sum_term1 + d_sum_term2 + d_sum_term3
    d2n_dlambda2 = (d_sum_dlambda * n - dn_dlambda_sum * dn_dlambda) / (n_sq)  # 单位：μm⁻²

    # 5. λ-ω导数转换（文档1/2隐含关系：ω=2πc/λ）
    dlambda_domega_s = -(lambda_um ** 2) / (2 * math.pi * c)  # 单位：s/rad
    d2lambda_domega2_s2 = (lambda_um ** 3) / (2 * (math.pi ** 2) * (c ** 2))  # 单位：s²/rad²

    # 6. 链式法则算角频率色散（文档2明确要求）
    dn_domega_s = dn_dlambda * dlambda_domega_s  # 原单位：s/rad
    d2n_domega2_s2 = d2n_dlambda2 * (dlambda_domega_s ** 2) + dn_dlambda * d2lambda_domega2_s2  # 原单位：s²/rad²

    # 7. 单位换算：s→fs（1fs=1e15s），s²→fs²（1fs²=1e30s²）
    dn_domega_fs = dn_domega_s * 1e15  # 换算后：fs/rad
    d2n_domega2_fs2 = d2n_domega2_s2 * 1e30  # 换算后：fs²/rad²

    return {
        "输入参数": {
            "波长": f"{lambda_nm}nm（转换为{lambda_um:.3f}μm）",
            "NSF11 Sellmeier系数B": [B1, B2, B3],
            "NSF11 Sellmeier系数C（μm²）": [C1, C2, C3]
        },
        "材料色散结果（时间单位：fs/fs²）": {
            "折射率n(λ)": f"{n:.6f}",
            "一阶角频率色散dn/dω": f"{dn_domega_fs:.6f} fs/rad",
            "二阶角频率色散d²n/dω²": f"{d2n_domega2_fs2:.6f} fs²/rad²"
        },
        "文档依据": {
            1: "ijest-1-007(prism pair).pdf：用Sellmeier公式计算n(λ)，链式法则转换色散导数",
            2: "1984_Fork_OPtLett.pdf：高阶色散（d²n/dλ²）的导数计算逻辑",
            3: "单位换算：仅量纲转换（1fs=1e-15s），不改变色散物理本质"
        }
    }


# ---------------------- 测试（默认920nm波长） ----------------------
if __name__ == "__main__":
    test_result = calculate_nsf11_dispersion()
    
    print("="*80)
    print("NSF11玻璃材料色散计算结果（文件2：nsf11_dispersion_calculator.py）")
    print("="*80)
    for key, val in test_result["输入参数"].items():
        print(f"  {key}: {val}")
    print("\n【材料色散结果】")
    for key, val in test_result["材料色散结果（时间单位：fs/fs²）"].items():
        print(f"  {key}: {val}")
    print("\n【文档依据】")
    for idx, basis in test_result["文档依据"].items():
        print(f"  {idx}. {basis}")
    print("="*80)