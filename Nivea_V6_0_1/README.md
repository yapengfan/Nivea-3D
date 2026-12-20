# Nivea V6.0.1　月廊

## V6.0.1 材质预览兼容修正

[原版 EEVEE](checks/eevee-original.png) · [修正版 EEVEE](checks/eevee-fixed.png) · [实际材质预览](checks/material-preview.png)

V6.0 的面部着色器在这台机器上超过 EEVEE 网格属性上限。此版让头部跳过不存在的衣物蒙版，按材质槽把身体上 14 路标量合并到 601 | Preview masks 的 RGB 通道。原始蒙版仍保留，后续修改身体蒙版请使用该颜色属性，通道映射在 Blender 文本 Nivea · V6.0.1 中。

Blender 5.3.1、Vulkan、RTX 4060 Laptop 实测材质预览第 1、169、265、371、465、580 帧并回到首帧。两个版本的 44 张内嵌图像、99 个基础网格与 UV、眼部数据及 18 个 Action 签名相符。第 1、265 帧同设置 Cycles 小图最大像素通道差为 1/255。原版崩溃栈指向视口网格属性读取，修正版测试未复现崩溃。

影片、画廊及动作检查数据沿用 V6.0。重建修正版时，在新的目标目录复制本版配套资源，排除 blend 文件。用 V6.0 原件运行以下命令，脚本会另存工程。

```text
blender -b ../Nivea_V6_0/Nivea_V6.0.blend --disable-autoexec --python-exit-code 1 -P scripts/build601.py -- ../rebuild601
```

## 交付内容

[Blender 工程](Nivea_V6.0.1.blend) · [完整短片](renders/Nivea_6.0.mp4) · [展示原图](renders/) · [检查数据](checks/)

![月廊](renders/cover.png)

使用 Blender 5.3.1 保存。工程内嵌 44 张贴图，无需运行脚本即可播放。下载完整目录后，双击 **showcase.html** 可离线查看 12 张原图、短片及行礼对照。方向键切换图片。影片为 Cycles 渲染，864 × 1080，24 fps，共 616 帧，约 25.67 秒，无声。

## 播放与编辑

打开工程，数字键盘 0 切换相机视图，空格播放。默认机位为 `600 | Showcase`。场景里的 `00  Nivea V6.0 • 月廊` 包含拱廊、地面、灯和展示机位。需要单独编辑角色时，可先换回 `500 | Nivea • six gestures`，再隐藏月廊集合。展示台背景随镜头调整朝向。

选择 `Dragon Girl | Rig`，在非线性动画编辑器中查看 `600 | Six gestures`。六段动作都有前缀 `600 | `，不带前缀的原动作仍保留在工程内。修改副本即可继续制作。原始 V5.9 工程适合完整回退，包括原来的衣物驱动和跟鞋。

| 时间线 | 动作 | 镜头 |
| --- | --- | --- |
| 1–120 | Serene_Breathing · 呼吸 | [正面](renders/front.png)转[背面](renders/back.png)，第 71 帧切镜 |
| 121–216 | Graceful_Bow · 行礼 | [全身行礼](renders/bow.png)，随重心下降 |
| 217–312 | Heart_To_Chest · 抚心 | [肩肘和手部](renders/heart.png) |
| 313–416 | Two_Hand_Welcome · 迎宾 | [双手展开](renders/welcome.png)，机位拉远 |
| 417–520 | Look_Around_Shy · 回眸 | [眼神](renders/gaze.png)和[回眸](renders/turn.png) |
| 521–616 | Joyful_Sway · 轻晃 | [全身](renders/joy.png)，镜头回到开场位置 |

## 动作变化

- 躯干与肩部带动上臂，前臂、手腕和各指错开起落。抚心和回眸时，靠近身体的手臂保留原本的接触时机。按动作分别调整翼根至翼尖、长发、袖片、腕坠和十二节尾链的延迟与回摆。
- 保留骨盆运动，按现有腿长反算髋、膝和脚踝，轻微调节腿链伸长量，在脚部抵消缩放。结果烘入动作副本，适用于本版六个原地动作。若改做行走，需重新规划支撑脚。鞋跟可在 `GPT_Body_Hair_Costume` 的 `600 | Heel contact` 中调节。
- 回眸及轻晃中，右侧开衩相邻五组裙骨按脚踝位置渐进避让。右臂深屈时，用九组 `600 | Elbow ease` 形态键让袖片和滚边同步避开前臂，35 个缝合点保持原位。
- 保留 99 个角色网格、199 根骨骼、现有贴背翼展、长发与眼部。与 V5.9 比对了基础几何、UV、44 张贴图、眼部节点及原有动作签名。逐帧对比了视线与眨眼输入。

## 同机位行礼对照

打开 **contact.html** 可切换鞋尖参考线。以下两列相隔两秒。

| 版本 | F121 起始 | F169 俯身 |
| --- | --- | --- |
| V5.9 | ![起始](renders/shoe_59_121.png) | ![俯身](renders/shoe_59_169.png) |
| V6.0 | ![起始](renders/shoe_60_121.png) | ![俯身](renders/shoe_60_169.png) |

## 检查和限制

- 六段共 616 个整帧，四个鞋底采样点相对首帧的最大水平漂移由 0.047495 降到约 0.0000003 个场景单位。416 个全身画面的最小边距约为画面对应边长的 7.95%。另 200 帧为主动取近景。
- 以骨端位置三阶差分的均方根衡量动作急变。左翼尖下降约 41%，尾尖下降约 41%，右袖末段下降约 42%。右侧开衩的 Skirt.03.04.R 因避让脚踝，该值由 0.0463 升至 0.0524。数值见 [motion.json](checks/motion.json)，仅用于同骨同帧率比较。
- 43 组衣物和身体检测在整帧未报告交叉。另查了翼、尾及服装等 87 对区域，保留翼根与连接件、尾根与后裙的连接重叠。23 个发区与 5 个翼尾部件在 1,231 个整帧和半帧采样中未检出交叉。
- **抚心右袖**在 129 个局部采样中，交叉样本从 13 个降至 6 个。剩余在 237.625–237.875 与 295.125–295.375 帧，涉及右前臂与活动袖片或滚边。24 fps 成片不取这些子帧。若做慢放、补帧或运动模糊，应优先复查。检测只覆盖列出的区域和采样时间。

## 复现

在本目录下执行。把 blender 换成本机的可执行文件路径。输出请使用新目录。正式静帧使用 32 采样，短片每帧 6 采样并降噪。不同设备渲染可能有细微差异。

```text
blender -b Nivea_V6.0.1.blend --disable-autoexec --python-exit-code 1 -P scripts/assets.py
blender -b Nivea_V6.0.1.blend --disable-autoexec --python-exit-code 1 -P scripts/render60.py -- ../replay/stills --samples 32 --shots hero front back profile bow heart welcome turn joy wing train gaze
blender -b Nivea_V6.0.1.blend --disable-autoexec --python-exit-code 1 -P scripts/render60.py -- ../replay/movie --width 864 --samples 6
blender -b --factory-startup --python-exit-code 1 -P scripts/encode59.py -- ../replay/movie ../replay/Nivea_6.0.mp4 1 616
```

从上一个制作版本重跑动画制作或两版对照需要本地 V5.9 底稿。下载 V6.0 即可直接编辑和重新渲染。外置贴图见 textures，映射和 SHA-256 见 [textures.json](textures.json)。

```text
blender -b ../Nivea_V5_9/Nivea_V5.9.blend --disable-autoexec --python-exit-code 1 -P scripts/build60.py -- ../rebuild60
blender -b Nivea_V6.0.1.blend --disable-autoexec --python-exit-code 1 -P scripts/audit60.py -- ../Nivea_V5_9/Nivea_V5.9.blend ../replay/checks
blender -b ../Nivea_V5_9/Nivea_V5.9.blend --disable-autoexec --python-exit-code 1 -P scripts/compare60.py -- ../replay/details
blender -b Nivea_V6.0.1.blend --disable-autoexec --python-exit-code 1 -P scripts/compare60.py -- ../replay/details
```

沿用 V5.4 素材记录。VRoid「おんなのこ１ロング」的眼眶曲线与眼线素材标为 CC0，该说明仅限引用的眼部素材。[原资产记录](https://github.com/GY19A/jev-stage#assets-and-licensing)
