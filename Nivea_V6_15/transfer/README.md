# Nivea V6.15 · 全角色移植包

直接导入 [Nivea_V6.15.glb](Nivea_V6.15.glb)。GLB 已内嵌所需的 10 张贴图。文件含 92 个蒙皮网格、199 个关节、177,408 个三角面和 6 个动作，使用米制单位、Y 轴向上、Z 轴朝前。部件开关、可编辑节点、舞台以及重新计算动态的工具保留在 [Blender 工程](https://github.com/yapengfan/Nivea-3D/releases/download/v6.15/Nivea_V6.15.blend)。

## 材质

| 资源 | 接法 |
| --- | --- |
| Satin、Pearl、Dragon、Jewel | 衣装与身体、头脸与银发、龙族部件、饰品，共四套 4096² 贴图 |
| BaseColor | sRGB。保留 GLB 各材质的颜色系数。仅对应的镂空材质用 Alpha 裁切，阈值 0.42 |
| ORM | 非颜色数据。R 为 1，G 接粗糙度，B 接金属度。没有单独的环境遮蔽烘焙 |
| 611_Amethyst、611_Mulberry | 紫瞳与透明睫线使用独立 sRGB 贴图。保留原分辨率、透明混合、边缘钳制和无光照着色 |

`maps/` 供手动接线。每个带图的网格只需 UV0。请使用本包对应的 UV0，直接套到原版的多 UV 工程上会错位。内衬用反向三角面和 0.15 毫米间隔隔开，避免裙外结纹映入内侧。口唇使用顶点颜色。保留 COLOR_0、KHR_materials_unlit、蒙皮和变形目标。

## 动作

| 动作 | 时间线播放区间 | 主要内容 |
| --- | ---: | --- |
| Serene_Breathing | 1–120 | 呼吸和自然眨眼 |
| Graceful_Bow | 121–216 | 俯身行礼和闭眼 |
| Heart_To_Chest | 217–312 | 抚胸 |
| Two_Hand_Welcome | 313–416 | 双手迎接 |
| Look_Around_Shy | 417–520 | 转头和视线变化 |
| Joyful_Sway | 521–616 | 轻快摆动 |

24 fps。各片段导出时包含下一段的起始采样，最后一段的第 617 帧是衔接采样。连续播放展示时间线时只用 1–616 帧。

同一个片段的骨架和形态键需要一起播放。55 个网格含动画校正形态。只播放骨骼曲线会丢失眨眼、发梢避让和布料修正。自定义动作请在 Blender 原工程内制作，现有校正随这六段动作烘焙，无法对新动作实时避碰。部分软件限制同时生效的形态键数，导入后应检查眼皮、长袖、披发和尾巴。

原材质的视角光、透光和细小压纹在通用材质中为近似效果，光照环境也会影响肤色和高光。已在 Blender 5.3.1 回读并切换六段动作。其他软件和游戏尚未测试。

## 原始角色形象设计来源 / Original character design

OpenAI - ChatGPT is the original character design by ZipZipPipe (2026), CC BY-NC-SA 4.0

OpenAI - GPT白龙娘（GPT）是由 ZipZipPipe 原创设计的角色（2026年），CC BY-NC-SA 4.0 许可

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 只标明原始形象设计的来源与许可。此处未对整个仓库、模型、贴图、绑定、动画或代码另作统一授权。
