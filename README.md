# Nivea · 白龙娘

**最新正式版 [V6.0.1 月廊](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.0.1)**　修复 EEVEE 材质预览中面部变成亮粉色的问题。保留 V6.0 的造型、44 张内嵌贴图、骨架和六段动作。

[下载 Blender 工程](https://github.com/yapengfan/Nivea-3D/releases/download/v6.0.1/Nivea_V6.0.1.blend) · [完整项目目录](Nivea_V6_0_1/) · [展示短片](https://github.com/yapengfan/Nivea-3D/raw/refs/heads/main/Nivea_V6_0_1/renders/Nivea_6.0.mp4) · [预览修复与制作说明](Nivea_V6_0_1/README.md)

![Nivea 月廊 · 全身、回眸、翼与抚心](Nivea_V6_0_1/renders/cover.png)

用 Blender 5.3.1 打开 `Nivea_V6.0.1.blend`，按空格播放 616 帧的展示动画。贴图已打包，可单独下载工程。将完整版本目录保存到本地后，打开 `showcase.html` 即可离线查看画廊和影片。

### 材质预览

| V6.0 | V6.0.1 |
| --- | --- |
| ![原版 EEVEE 粉色面部](Nivea_V6_0_1/checks/eevee-original.png) | ![修正版 EEVEE 正常肤色](Nivea_V6_0_1/checks/eevee-fixed.png) |

在 Blender 5.3.1、Vulkan、RTX 4060 Laptop 上切换六段动作的代表帧，未复现原版的视口崩溃。[查看实际视口截图](Nivea_V6_0_1/checks/material-preview.png)

[历史眼型对比](Nivea_V5_3B_Preview/Eyes_B_prime.png) · [B′ 试装存档](Nivea_V5_3B_Preview/)

## 正式版本

| 版本 | 内容 |
| --- | --- |
| [V6.0.1 月廊](Nivea_V6_0_1/) | 最新正式版，修复 EEVEE 面部着色异常，减少视口网格属性读取 |
| [V6.0 月廊](Nivea_V6_0/) | 六段动作协调、落脚与袖摆修正、展示场景和影片 |
| [V5.4 B′](Nivea_V5_4/) | 内倾眼眶、睫线和双眼独立眨眼联动 |
| [V5.3 Iris](Nivea_V5_3/) | 头发、肌肤、礼服和首饰材质，含 [全身预览](Nivea_V5_3/renders/rest.png) |
| [V5.2 Drape](Nivea_V5_2/) | 袖片随动与双手控制 |
| [V5.1 Silk](Nivea_V5_1/) | 肩袖交界、衣物穿插与眼睑调整 |
| [V5.0 Nivea](Nivea_V5_0/) | 六段动作与角色基础工程 |

各版均可独立打开。若要从头执行 V6.0 的增量制作脚本，需另备本地 V5.9 工作底稿。
