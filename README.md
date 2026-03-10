# GTO Assistant (CLI)

一个轻量级、可扩展的 **GTO 风格策略助手**，用于快速查询常见 6-max、100bb 现金局的翻前建议，目标是让体验更接近 GTO Wizard：

- 支持按场景查询（如 `BTN open`、`BB vs BTN open`、`SB vs CO open 3bet`）。
- 对任意两张手牌输出 **混合频率策略**（raise/call/fold）。
- 提供简单的策略解释，便于学习与复盘。
- 提供交互式 CLI，输入手牌即可快速获取建议。

> 说明：本项目并非完整求解器，而是一个可迭代的“GTO 风格训练器”基础框架。

## 快速开始

```bash
python gto_assistant.py --spot "BTN open" --hand "A5s"
```

交互模式：

```bash
python gto_assistant.py
```

## 支持场景（v1）

- `BTN open`
- `CO open`
- `BB vs BTN open`
- `SB vs CO open 3bet`

## 测试

```bash
python -m pytest -q
```

## 后续优化方向

- 增加翻后 c-bet / check-raise 频率库
- 增加更多筹码深度（40bb/200bb）
- 加入 exploit 模式（对抗池子倾向）
- 提供 Web UI + heatmap 矩阵展示
