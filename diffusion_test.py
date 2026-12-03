import numpy as np
from scipy import stats
from chaos_model import MemoryClusterSim

def bit_stream_to_string(bits):
    return ''.join(map(str, bits))

def frequency_test(bits):
    #"""频数测试"""
    n = len(bits)
    ones = sum(bits)
    zeros = n - ones
    chi_sq = ((ones - zeros) ** 2) / n
    p_value = stats.chi2.sf(chi_sq, 1)
    return p_value

def runs_test(bits):
    #"""游程测试"""
    n = len(bits)
    ones = sum(bits)
    zeros = n - ones
    
    if ones == 0 or zeros == 0:
        return 0.0
    runs = 1
    for i in range(1, n):
        if bits[i] != bits[i-1]:
            runs += 1
    
    # 期望游程数和方差
    expected_runs = 1 + 2 * (ones * zeros) / n
    variance = (2 * ones * zeros * (2 * ones * zeros - n)) / (n * n * (n - 1))
    z = (runs - expected_runs) / np.sqrt(variance)
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    return p_value

def block_frequency_test(bits, block_size=128):
    #"""块内频数测试"""
    n = len(bits)
    blocks = [bits[i:i+block_size] for i in range(0, n, block_size) if len(bits[i:i+block_size]) == block_size]
    
    if not blocks:
        return 0.0
    
    proportions = []
    for block in blocks:
        block_ones = sum(block)
        block_zero = block_size - block_ones
        prop = (block_ones - block_zero) / block_size
        proportions.append(prop)
    
    chi_sq = 4 * block_size * sum([(p ** 2) for p in proportions])
    p_value = stats.chi2.sf(chi_sq, len(blocks))
    return p_value

# ==================== 主测试 ====================
def main():
    print("=" * 60)
    print("混沌模型PRNG三项核心测试")
    print("=" * 60)
    
    # 1. 生成序列
    print("\n生成随机序列...")
    sim = MemoryClusterSim(
        alpha=1.2, decay_rate=0.98, d_close=0.3,
        loop_bonus=0.3, noise_std=0.5, recent_window=50
    )
    sim.add_initial(n_initial=10, spread=2.0)
    seq = sim.generate_chaotic_sequence(length=20000, discard=500)
    
    # 转为二进制比特流
    bits = [1 if v > 0.5 else 0 for v in seq]
    print(f"生成 {len(bits)} 个比特")
    
    # 2. 三项测试
    print("\n1. 频数测试...")
    p1 = frequency_test(bits)
    print(f"   p-value = {p1:.6f} {'✅ 通过' if p1 > 0.01 else '❌ 未通过'}")
    
    print("\n2. 游程测试...")
    p2 = runs_test(bits)
    print(f"   p-value = {p2:.6f} {'✅ 通过' if p2 > 0.01 else '❌ 未通过'}")
    
    print("\n3. 块内频数测试 (块大小128)...")
    p3 = block_frequency_test(bits, block_size=128)
    print(f"   p-value = {p3:.6f} {'✅ 通过' if p3 > 0.01 else '❌ 未通过'}")
    
    print("\n" + "=" * 60)
    if p1 > 0.01 and p2 > 0.01 and p3 > 0.01:
        print("✅ 三项核心测试全部通过，具备良好随机性")
    else:
        print("⚠️ 存在未通过项，建议调整模型参数或优化序列生成")
    print("=" * 60)

if __name__ == "__main__":
    main()