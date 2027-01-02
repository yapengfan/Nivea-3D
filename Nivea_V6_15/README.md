# Nivea V6.15 · 使用说明

用 Blender 5.3.1 打开 [Nivea_V6.15.blend](Nivea_V6.15.blend)。图片已嵌入，播放现成动作不需要运行 Python。材质预览可查看五官，用场景相机和 Cycles 查看正式效果。渲染参考见 [面部](renders/Nivea_matchHD.png)、[斜侧](renders/Nivea_angle.png)、[闭眼](renders/Nivea_blink.png) 和 [全身](renders/Nivea_front.png)。

## 操作

- **表情**　选中 Face | Animator，在物体属性的自定义属性中调整 Breath。0 为轻微闭唇微笑，1 为微启双唇。保留表情和口型控制。Head and hair | connected shell 的 Blink.L、Blink.R 控制左右眼，原有自动眨眼和视线联动保留。
- **部件**　Nivea | Parts 的 9 个开关默认全开，分别控制双翼、尾巴、双角、耳侧结饰、腰饰、两侧长袖片、腿环扣、臂结与裙缘结。长袖片开关保留上臂荷叶边，右侧仅在求值时隐藏对应面。[关闭示例](renders/Nivea_parts_off.png)
- **动作**　选中 Dragon Girl | Rig，进入非线性动画编辑器。静音 614 | Secondary • Inertia 可对比原始动作。调整角色动作前先另存副本。新动作需要重新计算附加动态，步骤与脚本见工程内的 6.14 · Dynamics 和 614_Rebake.py。
- **移植**　使用 [独立移植包](transfer/README.md)。通用材质中的高光、透光和压纹有简化。以原生工程的渲染为准。

| 动作 | 时间线播放区间 | 主要内容 |
| --- | ---: | --- |
| Serene_Breathing | 1–120 | 呼吸和自然眨眼 |
| Graceful_Bow | 121–216 | 俯身行礼和闭眼 |
| Heart_To_Chest | 217–312 | 抚胸 |
| Two_Hand_Welcome | 313–416 | 双手迎接 |
| Look_Around_Shy | 417–520 | 转头和视线变化 |
| Joyful_Sway | 521–616 | 轻快摆动 |

24 fps。各片段导出时包含下一段的起始采样，最后一段的第 617 帧是衔接采样。连续播放展示时间线时只用 1–616 帧。

[站姿](renders/Nivea_pose_060.png) · [行礼](renders/Nivea_pose_170.png) · [抚胸](renders/Nivea_pose_251.png) · [迎接](renders/Nivea_pose_350.png) · [转头](renders/Nivea_pose_454.png) · [摆动](renders/Nivea_pose_567.png)

## 工程结构与验证

- 98 个网格对象，首帧 95 个可见，求值后 174,605 个三角面，不含舞台。199 根骨骼。56 张内嵌贴图与 [资源索引](textures.json) 一致。
- V6.10 的 18 个 Action 与关键帧摘要逐项一致。新增 1 条附加动作。145 根辅助骨骼参与响应。六段动作的接缝处额外位移为零。独立的 23 帧抽查中，腿部对主裙和长袖、头发对翅膀、尾巴对长袖均无新增三角面交叉。这些结果只覆盖指定部位和采样帧。
- GLB 回读得到 92 个蒙皮网格、199 个关节和六个动作。每段各抽一帧比对 21 个部件，最大偏差 0.455 毫米，计算包含内衬间距。Khronos 校验为 0 错误、0 警告，另外两条信息提示眼部贴图使用非二次幂尺寸。未逐个验证其他引擎。
- [Blender 核查](checks/native615.json) · [动作回读](checks/compared.json) · [部件编号](checks/parts.json) · [GLB 校验](checks/validation.json) · [制作脚本](scripts/README.md)

## 原始角色形象设计来源 / Original character design

OpenAI - ChatGPT is the original character design by ZipZipPipe (2026), CC BY-NC-SA 4.0

OpenAI - GPT白龙娘（GPT）是由 ZipZipPipe 原创设计的角色（2026年），CC BY-NC-SA 4.0 许可

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 只标明原始形象设计的来源与许可。此处未对整个仓库、模型、贴图、绑定、动画或代码另作统一授权。
