#chaos_model.py
import numpy as np

class MemoryClusterSim:
    #"""
    #特征空间中的记忆自强化模型（闭环假说）
    #用于生成混沌伪随机序列
    #"""
    def __init__(self, alpha=1.2, theta=0.01, decay_rate=0.99,
                 d_close=0.3, loop_bonus=0.5, r_max=10.0, r_min=1.0,
                 noise_std=0.2, recent_window=50):
        self.alpha = alpha
        self.theta = theta
        self.decay_rate = decay_rate
        self.d_close = d_close
        self.loop_bonus = loop_bonus
        self.r_max = r_max
        self.r_min = r_min
        self.noise_std = noise_std
        self.recent_window = recent_window

        self.positions = []   # 每个记忆点的坐标 (x, y)
        self.r_values = []    # 每个点的强度 r
        self.loop_count = []  # 每步闭环参与点数（可选）

    def add_initial(self, n_initial=10, center=0.0, spread=1.0):
        for _ in range(n_initial):
            self.positions.append(np.random.randn(2) * spread + center)
            self.r_values.append(self.r_min)

    def compute_weighted_memory(self, n):
        h = np.zeros(2)
        total_weight = 0.0
        for k in range(n):
            dist = max(1, n - k)   # 时间距离，最近为1
            weight = self.r_values[k] / (dist ** self.alpha)
            if weight > self.theta:
                h += weight * self.positions[k]
                total_weight += weight
        if total_weight > 0:
            h /= total_weight
        return h

    def find_cliques_involving_new(self, new_pos):
        #"""检测新点与历史点形成的完全子图（K3团）"""
        if len(self.positions) < 2:
            return set()
        # 可选：只检查最近 recent_window 个点
        start_idx = max(0, len(self.positions) - self.recent_window)
        indices = list(range(start_idx, len(self.positions)))
        # 计算新点到各历史点的距离
        dist_to_new = {}
        for i in indices:
            dist_to_new[i] = np.linalg.norm(new_pos - self.positions[i])
        close_pts = [i for i in indices if dist_to_new[i] < self.d_close]
        if len(close_pts) < 2:
            return set()
        involved = set()
        for idx_a in range(len(close_pts)):
            i = close_pts[idx_a]
            for idx_b in range(idx_a+1, len(close_pts)):
                j = close_pts[idx_b]
                if np.linalg.norm(self.positions[i] - self.positions[j]) < self.d_close:
                    involved.add(i)
                    involved.add(j)
        return involved

    def step(self):
        n = len(self.positions)
        if n == 0:
            new_pos = np.random.randn(2) * self.noise_std
        else:
            h = self.compute_weighted_memory(n)
            new_pos = h + self.noise_std * np.random.randn(2)
        # 检测闭环并强化
        involved = self.find_cliques_involving_new(new_pos)
        for idx in involved:
            self.r_values[idx] = min(self.r_values[idx] + self.loop_bonus, self.r_max)
        # 全局衰减
        for i in range(n):
            self.r_values[i] = max(self.r_values[i] * self.decay_rate, self.r_min)
        # 添加新点
        self.positions.append(new_pos)
        self.r_values.append(self.r_min)
        self.loop_count.append(len(involved))
        return new_pos   # 返回新点的坐标

    def generate_chaotic_sequence(self, length, discard=100, use_x=True):
    # 先运行 discard 步，不记录
        for _ in range(discard):
            self.step()
    
        seq = []
        prev_val = None
        for _ in range(length):
            pos = self.step()
            curr_val = pos[0] if use_x else pos[1]
        
            if prev_val is not None:
            # 取相邻差值，并放大 10 倍以增加分散性
                diff = (curr_val - prev_val) * 10
                seq.append(diff)
            else:
            # 第一个值没有前驱，暂时跳过或取 0
            # 为了保证长度，我们可以用 curr_val 本身作为第一个值
                seq.append(curr_val)
        
            prev_val = curr_val
    
    # 确保 seq 长度正好为 length（上面可能因为 diff 导致少一个）
        if len(seq) < length:
        # 补足长度（用最后一个差值重复）
            while len(seq) < length:
                seq.append(seq[-1] if seq else 0)
    
    # 均匀化处理（保持不变）
        ranks = np.argsort(np.argsort(seq))
        seq = (ranks / len(seq)).tolist()
        return seq