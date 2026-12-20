# Nivea · 白龙娘

**最新正式版 [V6.1 月廊 · 性能优化版](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.1)**

[下载 Blender 工程](https://github.com/yapengfan/Nivea-3D/releases/download/v6.1/Nivea_V6.1.blend) · [完整项目目录](Nivea_V6_1/) · [展示短片](https://github.com/yapengfan/Nivea-3D/raw/refs/heads/main/Nivea_V6_1/renders/Nivea_6.0.mp4) · [制作说明与测试记录](Nivea_V6_1/README.md)

用 Blender 5.3.1 打开 `Nivea_V6.1.blend`，等待首次材质加载完成，按空格播放六段动作。44 张贴图已内嵌，无需安装插件。日常查看使用材质预览，最终出图请保留 Cycles 引擎。下载完整目录后，可打开 `showcase.html` 离线查看画廊和影片。

| [全身 · 第 1 帧](Nivea_V6_1/renders/cycles61-1.png) | [回眸 · 第 465 帧](Nivea_V6_1/renders/cycles61-465.png) |
| --- | --- |
| ![Nivea 月廊全身](Nivea_V6_1/renders/cycles61-1.png) | ![Nivea 回眸近景](Nivea_V6_1/renders/cycles61-465.png) |

### V6.1 材质预览

在 RTX 4060 Laptop 上使用 Blender 5.3.1、Vulkan 和 2098 × 1314 视口，关闭自动跳帧后连续播放全部 616 帧。平均帧率从 V6.0.1 的 **8.90 fps** 提升至 **23.97 fps**。首次加载时间不计入播放速度，实际表现随设备和负载变化。

46 个材质新增轻量预览输出，头部两组遮罩在视口合并计算。原始网格、UV、权重、199 根骨骼和六段动作均保留。预览的反光、微小起伏和阴影会与 Cycles 有细微差别。上方两张图取自 V6.1 的 Cycles 实测，展示短片沿用 V6.0。

[视口截图](Nivea_V6_1/checks/6.1/preview-turn.png) · [完整回放计时](Nivea_V6_1/checks/6.1/finalfull-full.json) · [工程数据核对](Nivea_V6_1/checks/6.1/identity61.json) · [Cycles 对比](Nivea_V6_1/checks/6.1/cycles61.json)

[历史眼型对比](Nivea_V5_3B_Preview/Eyes_B_prime.png) · [B′ 试装存档](Nivea_V5_3B_Preview/)

## 正式版本

| 版本 | 内容 |
| --- | --- |
| [V6.1 月廊](Nivea_V6_1/) | 最新正式版，优化实时材质预览及动画播放 |
| [V6.0.1 月廊](Nivea_V6_0_1/) | 修复 EEVEE 面部着色异常，减少视口网格属性读取 |
| [V6.0 月廊](Nivea_V6_0/) | 六段动作协调、落脚与袖摆修正、展示场景和影片 |
| [V5.4 B′](Nivea_V5_4/) | 内倾眼眶、睫线和双眼独立眨眼联动 |
| [V5.3 Iris](Nivea_V5_3/) | 头发、肌肤、礼服和首饰材质，含 [全身预览](Nivea_V5_3/renders/rest.png) |
| [V5.2 Drape](Nivea_V5_2/) | 袖片随动与双手控制 |
| [V5.1 Silk](Nivea_V5_1/) | 肩袖交界、衣物穿插与眼睑调整 |
| [V5.0 Nivea](Nivea_V5_0/) | 六段动作与角色基础工程 |

各版均可独立打开。若要从头执行 V6.0 的增量制作脚本，需另备本地 V5.9 工作底稿。
