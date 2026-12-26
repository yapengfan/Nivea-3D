# Nivea · 白龙娘

**[V6.8 月廊 · 角色轻量化正式版](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.8)**

[下载 Blender 工程](https://github.com/yapengfan/Nivea-3D/releases/download/v6.8/Nivea_V6.8.blend) · [完整项目](Nivea_V6_8/) · [优化记录与检查方法](Nivea_V6_8/README.md) · [渲染图](Nivea_V6_8/renders/)

使用 Blender 5.3.1 打开 `Nivea_V6.8.blend`，按空格播放六段动作。工程内嵌 50 张贴图，单独下载即可使用。若要编辑源贴图，可下载完整目录。舞台装饰曲线默认在视口隐藏，最终 Cycles 渲染仍显示舞台。

![Nivea V6.8 全身渲染](Nivea_V6_8/renders/Nivea_full.png)

## 本版变化

- 延续 V6.1 的材质预览与六段动作，整合后续面部、饰品贴合修正和服装纹样的材质优化。
- 双手降低一级细分，重新贴合并绑定指甲。六处编结保留镂空，同时精简裙袖滚边、发丝高光、腿环与腰饰镶座。
- 第 1 帧可见角色从本地 V6.3 基线的 255,233 个三角面降至 **170,387 个**，减少 33.2%，不含舞台。极近距离观察时手指和鬓角结饰外弧略有折面。
- 保留 199 根骨骼、六段 NLA 动作及相机。全片 616 帧，24 fps。已在 Blender 中抽查八个时间点，未对本版重新测量播放帧率。

| 发丝与眼部 | 鬓角编结 |
| --- | --- |
| ![前发](Nivea_V6_8/renders/Nivea_frontlock.png) | ![鬓角](Nivea_V6_8/renders/Nivea_temple.png) |

[双手与指甲](Nivea_V6_8/renders/Nivea_hand.png) · [袖口](Nivea_V6_8/renders/Nivea_sleeve.png) · [腿环](Nivea_V6_8/renders/Nivea_garter.png)

## 历史工程

主分支保留当前工程。早期工程、制作脚本和旧版影片可在 [V6.1 完整快照](https://github.com/yapengfan/Nivea-3D/tree/v6.1) 查阅。

[V6.1 性能优化版](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.1) · [V6.0.1 材质预览修复版](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.0.1) · [V5.4 B′](https://github.com/yapengfan/Nivea-3D/releases/tag/v5.4)
