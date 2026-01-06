import matplotlib.pyplot as plt
import numpy as np

# 数据
months = ['5月', '6月', '7月', '8月', '9月', '10月', '11月']
quantity = [18, 245, 11, 130, 26, 509, 2169]
failure_rate = [22, 64, 63, 70, 71, 49, 25]

# 创建图形和双轴
fig, ax1 = plt.subplots(figsize=(12, 7))

# 柱状图（数量）- 使用对数刻度
bars = ax1.bar(months, quantity, color='steelblue', alpha=0.7, label='节点数量')
ax1.set_ylabel('节点数量', color='steelblue', fontsize=12)
ax1.set_yscale('log')  # 对数刻度
ax1.tick_params(axis='y', labelcolor='steelblue')
ax1.set_ylim(1, 10000)  # 对数刻度范围

# 在柱子上添加数值标签（原始值）
for bar, q in zip(bars, quantity):
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height*1.05,
             f'{q}', ha='center', va='bottom', fontsize=10, color='steelblue')

# 创建第二个Y轴（故障率）
ax2 = ax1.twinx()
line = ax2.plot(months, failure_rate, color='crimson', marker='o',
                linewidth=3, markersize=8, label='故障率')
ax2.set_ylabel('故障率 (%)', color='crimson', fontsize=12)
ax2.set_ylim(0, 80)
ax2.tick_params(axis='y', labelcolor='crimson')
ax2.grid(True, alpha=0.3)

# 在折线点上添加数值标签
for x, y in zip(months, failure_rate):
    ax2.text(x, y+2, f'{y}%', ha='center', va='bottom',
             fontsize=11, color='crimson', fontweight='bold')

# 添加50%参考线
ax2.axhline(y=50, color='gray', linestyle='--', alpha=0.5, linewidth=1)
ax2.text(6.5, 52, '50% 基准线', color='gray', fontsize=10)

# 添加标题和图例
plt.title('生产节点数量与故障率月度趋势（5-11月）', fontsize=14, fontweight='bold', pad=20)

# 合并图例
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

# 调整布局
plt.tight_layout()
plt.show()