#"""
#S盒优化与指标计算
#包含：排序法生成基础S盒 + Arnold置乱 + 仿射变换
#自动计算6个密码学指标
#"""

import numpy as np
import matplotlib.pyplot as plt
from chaos_model import MemoryClusterSim

# ==================== S盒生成（优化版） ====================

def generate_sbox_rank(sim, sample_size=1024, discard=200):
    #"""
    #先生成 sample_size 个混沌值，再随机抽取256个用于排序
    #增加样本量可以降低相邻值之间的相关性
    #"""
    seq = sim.generate_chaotic_sequence(length=sample_size, discard=discard)
    # 随机抽取256个值
    indices = np.random.choice(sample_size, 256, replace=False)
    sampled = [seq[i] for i in indices]
    indexed = list(enumerate(sampled))
    indexed.sort(key=lambda x: x[1])
    sbox = [idx for idx, _ in indexed]
    return sbox

def arnold_scramble(sbox, iterations=12):
    #"""
    #Arnold置乱（16x16矩阵）
    #破坏S盒中的局部规律，降低DP和LP
    #"""
    n = 16
    matrix = np.array(sbox).reshape(n, n)
    for _ in range(iterations):
        new_matrix = np.zeros_like(matrix)
        for i in range(n):
            for j in range(n):
                new_i = (i + j) % n
                new_j = (i + 2 * j) % n
                new_matrix[new_i, new_j] = matrix[i, j]
        matrix = new_matrix
    return matrix.flatten().astype(int).tolist()

def double_arnold(sbox):
    #"""
    #二次Arnold置乱：先置乱，再转置，再置乱
    #"""
    # 第一次置乱
    sbox = arnold_scramble(sbox, iterations=12)
    # 转置（16x16矩阵）
    matrix = np.array(sbox).reshape(16, 16).T
    sbox = matrix.flatten().astype(int).tolist()
    # 第二次置乱
    sbox = arnold_scramble(sbox, iterations=16)
    return sbox

def double_affine(sbox):
    #"""
    #双重仿射变换：两次不同的仿射变换
    #仿射变换公式：y = (a * x + b) mod 256，a必须为奇数
    #"""
    # 第一次仿射
    a1, b1 = 0x95, 0x33   # 149, 51
    sbox = [(a1 * x + b1) % 256 for x in sbox]
    # 第二次仿射
    a2, b2 = 0x6D, 0x11   # 109, 17
    sbox = [(a2 * x + b2) % 256 for x in sbox]
    return sbox

def generate_sbox_optimized(sim):
    print("  步骤1: 生成高质量混沌序列 (2048个值，跳跃采样，丢弃500步)...")
    # 先丢弃足够多的步数
    for _ in range(500):
        sim.step()
    seq = []
    for _ in range(2048):
        pos = sim.step()
        seq.append(pos[0])
        # 跳跃3步
        for _ in range(3):
            sim.step()
    
    print("  步骤2: 均匀间隔采样构建基础S盒...")
    step = len(seq) // 256
    sampled = [seq[i * step] for i in range(256)]
    indexed = list(enumerate(sampled))
    indexed.sort(key=lambda x: x[1])
    sbox = [idx for idx, _ in indexed]
    
    print("  步骤3: Fisher-Yates洗牌算法...")
    # 生成洗牌用的混沌序列
    for _ in range(500):  # 额外丢弃
        sim.step()
    shuffle_seq = []
    for _ in range(256):
        pos = sim.step()
        shuffle_seq.append(pos[0])
        for _ in range(2):
            sim.step()
    
    for i in range(255, 0, -1):
        j = int(shuffle_seq[i] * (i + 1)) % (i + 1)
        sbox[i], sbox[j] = sbox[j], sbox[i]
    
    print("  步骤4: 双重仿射变换...")
    a1, b1 = 0x95, 0x33
    sbox = [(a1 * x + b1) % 256 for x in sbox]
    a2, b2 = 0x6D, 0x11
    sbox = [(a2 * x + b2) % 256 for x in sbox]
    
    return sbox

# ==================== S盒指标计算 ====================

def is_bijective(sbox):
    #"""检查双射性"""
    return len(set(sbox)) == 256

def nonlinearity(sbox):
    #""非线性度"""
    n = 8
    max_nl = 0
    for byte in range(n):
        func = [(sbox[x] >> byte) & 1 for x in range(256)]
        walsh = np.zeros(256, dtype=int)
        for a in range(256):
            for x in range(256):
                walsh[a] += ((-1) ** (func[x] ^ (bin(x & a).count('1') % 2)))
        max_walsh = max(abs(w) for w in walsh)
        nl = (2 ** (n-1)) - (max_walsh // 2)
        max_nl = max(max_nl, nl)
    return max_nl

def sac(sbox):
    #"""严格雪崩准则 (SAC)"""
    n = 8
    total_dev = 0
    for bit_in in range(n):
        for bit_out in range(n):
            count = 0
            for x in range(256):
                x_flip = x ^ (1 << bit_in)
                if ((sbox[x] >> bit_out) & 1) != ((sbox[x_flip] >> bit_out) & 1):
                    count += 1
            prob = count / 256
            total_dev += abs(prob - 0.5)
    return total_dev / (n * n)

def bic(sbox):
    #"""输出比特间独立性 (BIC)"""
    n = 8
    total_corr = 0
    for bit1 in range(n):
        for bit2 in range(bit1+1, n):
            func1 = [(sbox[x] >> bit1) & 1 for x in range(256)]
            func2 = [(sbox[x] >> bit2) & 1 for x in range(256)]
            corr = 0
            for x in range(256):
                corr += ((-1) ** (func1[x] ^ func2[x]))
            total_corr += abs(corr) / 256
    return total_corr / (n * (n-1) // 2)

def dp(sbox):
    #"""差分概率 (DP)"""
    max_dp = 0
    for delta_in in range(1, 256):
        for delta_out in range(256):
            count = 0
            for x in range(256):
                if (sbox[x] ^ sbox[x ^ delta_in]) == delta_out:
                    count += 1
            max_dp = max(max_dp, count / 256)
    return max_dp

def lp(sbox):
    #"""线性概率 (LP)"""
    max_lp = 0
    for a in range(1, 256):
        for b in range(1, 256):
            count = 0
            for x in range(256):
                if (bin(x & a).count('1') % 2) == (bin(sbox[x] & b).count('1') % 2):
                    count += 1
            bias = abs(count / 256 - 0.5)
            max_lp = max(max_lp, bias)
    return max_lp

# ==================== 主程序 ====================

def main():
    print("=" * 60)
    print("混沌动态S盒优化与指标分析")
    print("=" * 60)
    
    # 1. 初始化混沌模型
    print("\n1. 初始化混沌模型...")
    sim = MemoryClusterSim(
        alpha=1.2,
        decay_rate=0.98,
        d_close=0.3,
        loop_bonus=0.3,
        noise_std=0.5,
        recent_window=50
    )
    sim.add_initial(n_initial=10, spread=2.0)
    # 运行2000步，积累positions
    for _ in range(2000):
        sim.step()
    print(f"   生成 {len(sim.positions)} 个混沌点")
    
    # 2. 生成优化版S盒
    print("\n2. 生成优化版S盒...")
    sbox = generate_sbox_optimized(sim)
    
    # 3. 计算指标
    print("\n3. 计算密码学指标...")
    results = {
        "双射性": is_bijective(sbox),
        "非线性度": nonlinearity(sbox),
        "严格雪崩准则(SAC)": sac(sbox),
        "输出比特间独立性(BIC)": bic(sbox),
        "差分概率(DP)": dp(sbox),
        "线性概率(LP)": lp(sbox)
    }
    
    # 4. 输出结果
    print("\n" + "=" * 60)
    print("S盒指标结果")
    print("=" * 60)
    print(f"1. 双射性:        {'✅ 通过' if results['双射性'] else '❌ 失败'}")
    print(f"2. 非线性度:      {results['非线性度']:.2f} (AES S盒≈112, 越大越好)")
    print(f"3. 严格雪崩准则:  偏差 = {results['严格雪崩准则(SAC)']:.4f} (0为完美)")
    print(f"4. 输出比特间独立性: 相关性 = {results['输出比特间独立性(BIC)']:.8f} (0为完美)")
    print(f"5. 差分概率(DP):  {results['差分概率(DP)']:.4f} (AES S盒≈0.0156, 越小越好)")
    print(f"6. 线性概率(LP):  {results['线性概率(LP)']:.4f} (越小越好)")
    
    print("\n" + "=" * 60)
    print("参考标准 (AES S盒):")
    print("  非线性度: 112")
    print("  差分概率: 0.0156 (4/256)")
    print("  线性概率: 0.0625 (16/256)")
    print("=" * 60)
    
    # 5. 综合评价
    print("\n综合评价:")
    if results["非线性度"] >= 110:
        print("  ✅ 非线性度优秀，能抵抗线性攻击")
    elif results["非线性度"] >= 100:
        print("  ✅ 非线性度良好")
    else:
        print("  ⚠️ 非线性度偏低，需继续优化")
    
    if results["差分概率(DP)"] <= 0.02:
        print("  ✅ 差分概率达标，能抵抗差分攻击")
    elif results["差分概率(DP)"] <= 0.03:
        print("  ⚠️ 差分概率接近达标")
    else:
        print("  ❌ 差分概率偏高，需要进一步优化")
    
    if results["严格雪崩准则(SAC)"] <= 0.05:
        print("  ✅ 严格雪崩准则良好")
    else:
        print("  ⚠️ 严格雪崩准则偏差较大")
    
    # 6. 可选：输出S盒前20个值
    print(f"\n优化后S盒前20个值: {sbox[:20]}")
    
    return results

if __name__ == '__main__':
    main()