# Nivea · 白龙娘

[**V6.10 月廊 · 正式版**](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.10) · [查看改动](CHANGELOG.md) · [渲染图](Nivea_V6_10/renders/) · [制作和核验说明](Nivea_V6_10/README.md)

| 按用途下载 | 内容 |
| --- | --- |
| [完整角色 · Blender](https://github.com/yapengfan/Nivea-3D/releases/download/v6.10/Nivea_V6.10.blend) | 在 Blender 5.3.1 中打开即可使用。内嵌 52 张贴图，按空格播放六段动作。 |
| [身体与衣装 · GLB](https://github.com/yapengfan/Nivea-3D/releases/download/v6.10/Nivea_Body_UV0.glb) | 14 件带蒙皮的局部网格、一套 UV0 和两张内嵌 4K 贴图，供跨软件移植。 |
| [身体移植包 · ZIP](https://github.com/yapengfan/Nivea-3D/releases/download/v6.10/Nivea_V6.10_Body_UV0.zip) | GLB、独立 PNG、分开的粗糙度与金属度、回读渲染和接线说明。 |
| [完整项目 · 源文件](https://github.com/yapengfan/Nivea-3D/archive/refs/tags/v6.10.zip) | 可编辑工程、材质资源、制作脚本、检查记录与渲染。 |

**需要头脸、头发、双翼、龙尾和动画时，请下载完整 Blender 工程。** 身体移植包使用独立展开的 UV0，贴图须与包内网格配套使用。[查看移植说明](Nivea_V6_10/transfer/README.md)

![Nivea V6.10 正面全身](Nivea_V6_10/renders/Nivea_front.png)

## 本版更新

本版整合眼周曲面修复和肩背材质更新。保留 199 根骨骼、六段 NLA 动作及展示相机。全片 616 帧，24 fps。第 1 帧可见角色合计 170,443 个三角面，不含舞台。

### 肩背与领口

清理肩胛与后腰的灰紫色块，重绘领缘、银线和背部刺绣。为对照皮肤和布料的交界，下图在同一机位临时隐藏遮挡的部件。

![肩背修复前后](Nivea_V6_10/renders/Nivea_back_compare.png)

[完整背面](Nivea_V6_10/renders/Nivea_back.png) · [斜后方](Nivea_V6_10/renders/Nivea_turn.png) · [GLB 回读](Nivea_V6_10/renders/GLB_skin.png)

### 眼周与眨眼

修平旧眼窝的凹陷和上睫线凸棱，保留正面眼型、贴图和眨眼控制。上排对比底层皮肤曲面，下排显示原有眼部图层。

![V6.9 眼周修复，已合入 V6.10](Nivea_V6_10/history/eyes69/renders/Nivea_eye_compare.png)

[眨眼过渡](Nivea_V6_10/history/eyes69/renders/Nivea_half.png) · [闭眼](Nivea_V6_10/history/eyes69/renders/Nivea_blink.png) · [眼周修复记录](Nivea_V6_10/history/eyes69/README.md)

## 历史版本

主分支保留当前工程。可在版本标签中查看旧版源文件和制作记录。

[V6.8 轻量化正式版](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.8) · [V6.1 完整快照](https://github.com/yapengfan/Nivea-3D/tree/v6.1) · [V6.0.1 材质预览修复](https://github.com/yapengfan/Nivea-3D/releases/tag/v6.0.1) · [V5.4 B′](https://github.com/yapengfan/Nivea-3D/releases/tag/v5.4)
