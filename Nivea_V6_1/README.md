# Nivea V6.1　月廊

[打开 Blender 工程](Nivea_V6.1.blend) · [正式全身图](renders/cycles61-1.png) · [回眸近景](renders/cycles61-465.png) · [离线画廊](showcase.html) · [动作短片](renders/Nivea_6.0.mp4)

在 Blender 5.3.1 中打开工程，等材质首次加载完成后按空格播放。Layout 默认使用**材质预览**，保留月廊、相机、场景灯光和原环境。只需这份内嵌贴图的工程，无需安装插件或启用脚本。

- 查看完整反光、刺绣的细小起伏与阴影时，用 **Z → 渲染** 或 **F12**。最终出图请保持 **Cycles**。若改用 EEVEE 渲染，会使用与材质预览相同的轻量分支。
- 需要快速检查关节、轮廓和蒙皮变形时，可用 **Z → 实体**。返回时用 **Z → 材质预览**。
- 工程保持 24 fps，播放同步设置沿用原版的丢帧模式。下列计时在单独的 Blender 进程中关闭自动跳帧，未改变交付文件的设置。

## 播放表现

Blender 5.3.1、RTX 4060 Laptop、Vulkan、2098 × 1314 视口。原版和新版使用同一相机、灯光及材质预览模式。视口预热后记录画出的不同帧，忽略重复重绘。未将首次载入、着色器编译或最终出图计入播放速度。

| 全部 616 帧 | V6.0.1 | V6.1 |
| --- | ---: | ---: |
| 平均帧率 | 8.90 fps | 23.97 fps |
| 帧间隔中位数 | 108.2 ms | 40.8 ms |
| 最长帧间隔 | 199.6 ms | 85.1 ms |

表中数据来自本机的独立运行。全程帧号连续，V6.1 有一次帧间隔超过 60 ms。不同显卡、窗口大小、供电情况和同时运行的程序都会影响结果。另对各动作抽取相同的约 40 帧短段，去掉开播两帧后计时，短段读数可略高于标称帧率。

| 动作 | 采样帧 | V6.0.1 fps | V6.1 fps |
| --- | ---: | ---: | ---: |
| 呼吸 | 3–42 | 13.60 | 24.11 |
| 行礼 | 147–186 | 11.16 | 24.39 |
| 抚心 | 242–281 | 11.61 | 24.37 |
| 迎宾 | 341–380 | 8.04 | 24.00 |
| 回眸 | 447–486 | 10.49 | 24.25 |
| 轻晃 | 553–592 | 6.78 | 24.31 |

[原版连续播放](checks/6.1/basefull-full.json) · [新版连续播放](checks/6.1/finalfull-full.json) · [原版分段](checks/6.1/base601-six.json) · [新版分段](checks/6.1/finalsix-six.json)

## 哪些计算发生了变化

1. 为 46 个材质增加独立的 `610 · Preview` 输出。沿用原始贴图、纹样、衣料正反面、眼周遮罩和表情输入，简化部分微观凹凸、各向异性、次表面与多层反射。眼线、虹膜和口唇材质不切换分支。正式 Cycles 节点仍可编辑。
2. 长发的预览高光依据 UV 梯度与变形表面法线计算方向，省去每帧重建部分切线的开销。EEVEE 降低阴影分辨率与采样步数，关闭快速全局光照和时间重投影，保留 16 个视口采样。静帧近看可能有细小光泽差别，快速移动时边缘及阴影可能有噪点。
3. 头部网格的两组遮罩由视口专用的 `610 | Head masks • viewport` 几何节点一次读取。沿用原有两个顶点组，网格本体不删点。原两个 Mask 继续负责渲染。编辑组权重可同步影响两条路径，修改遮罩阈值时需同步节点组内的两个比较值。若要退回原视口处理，先关掉 610 遮罩，再打开两项原 Mask 的显示器开关。
4. 未降面、压缩贴图或改动角色骨骼、权重、形态键、动画关键帧、相机轨迹及 Cycles 出图参数。原始灯光、地面与舞台曲线仍然开启。没有修改整机 Blender 偏好设置。

## 核验

- [工程比对](checks/6.1/identity61.json) 覆盖 99 个网格、UV、47 组形态键数据、44 张内嵌图像、199 根骨骼、18 个动作数据块、6 段 NLA 和 Cycles 着色路径。第 60、169、265、371、465、580 帧的 96 个可见可渲染网格世界坐标逐点相同。
- [Cycles 逐像素对比](checks/6.1/cycles61.json) 使用 1440 × 1800、24 采样、降噪，重新渲染两版的第 1 帧与第 465 帧。两帧 RGB 单通道最大差值均为 1/255。其余画廊静帧和影片沿用 V6.0，未全片重渲染。
- 材质预览实拍包括[正面](checks/6.1/preview-front.png)、[背面](checks/6.1/preview-back.png)、[抚心](checks/6.1/preview-heart.png)、[回眸](checks/6.1/preview-turn.png)。旧版的动作检测、素材记录和已知袖口子帧穿插保留在下方。

## 复测与重建

下列命令以本目录为起点。重建使用相邻的 V6.0.1 原件及空白输出目录，生成内嵌贴图的工程。若要连同画廊和独立贴图一起移动，请复制完整版本目录。视口测试脚本会在计时结束时关闭它启动的 Blender 进程，请单独执行命令。

```text
blender -b --disable-autoexec ../Nivea_V6_0_1/Nivea_V6.0.1.blend --python-exit-code 1 -P scripts/build61.py -- ../rebuild61/Nivea_V6.1.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/verify61.py -- ../Nivea_V6_0_1/Nivea_V6.0.1.blend Nivea_V6.1.blend ../rebuild61/identity.json
blender --disable-autoexec -M Nivea_V6.1.blend --python-exit-code 1 -P scripts/view.py -- full ../rebuild61/play
blender --disable-autoexec -M Nivea_V6.1.blend --python-exit-code 1 -P scripts/view.py -- six ../rebuild61/play
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/compare_cycles61.py -- ../Nivea_V6_0_1/Nivea_V6.0.1.blend Nivea_V6.1.blend ../rebuild61/comparison
```

## 沿用的 V6.0 制作记录

### 播放与编辑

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

### 动作变化

- 躯干与肩部带动上臂，前臂、手腕和各指错开起落。抚心和回眸时，靠近身体的手臂保留原本的接触时机。按动作分别调整翼根至翼尖、长发、袖片、腕坠和十二节尾链的延迟与回摆。
- 保留骨盆运动，按现有腿长反算髋、膝和脚踝，轻微调节腿链伸长量，在脚部抵消缩放。结果烘入动作副本，适用于本版六个原地动作。若改做行走，需重新规划支撑脚。鞋跟可在 `GPT_Body_Hair_Costume` 的 `600 | Heel contact` 中调节。
- 回眸及轻晃中，右侧开衩相邻五组裙骨按脚踝位置渐进避让。右臂深屈时，用九组 `600 | Elbow ease` 形态键让袖片和滚边同步避开前臂，35 个缝合点保持原位。
- 保留 99 个角色网格、199 根骨骼、现有贴背翼展、长发与眼部。与 V5.9 比对了基础几何、UV、44 张贴图、眼部节点及原有动作签名。逐帧对比了视线与眨眼输入。

### 同机位行礼对照

打开 **contact.html** 可切换鞋尖参考线。以下两列相隔两秒。

| 版本 | F121 起始 | F169 俯身 |
| --- | --- | --- |
| V5.9 | ![起始](renders/shoe_59_121.png) | ![俯身](renders/shoe_59_169.png) |
| V6.0 | ![起始](renders/shoe_60_121.png) | ![俯身](renders/shoe_60_169.png) |

### 检查和限制

- 六段共 616 个整帧，四个鞋底采样点相对首帧的最大水平漂移由 0.047495 降到约 0.0000003 个场景单位。416 个全身画面的最小边距约为画面对应边长的 7.95%。另 200 帧为主动取近景。
- 以骨端位置三阶差分的均方根衡量动作急变。左翼尖下降约 41%，尾尖下降约 41%，右袖末段下降约 42%。右侧开衩的 Skirt.03.04.R 因避让脚踝，该值由 0.0463 升至 0.0524。数值见 [motion.json](checks/motion.json)，仅用于同骨同帧率比较。
- 43 组衣物和身体检测在整帧未报告交叉。另查了翼、尾及服装等 87 对区域，保留翼根与连接件、尾根与后裙的连接重叠。23 个发区与 5 个翼尾部件在 1,231 个整帧和半帧采样中未检出交叉。
- **抚心右袖**在 129 个局部采样中，交叉样本从 13 个降至 6 个。剩余在 237.625–237.875 与 295.125–295.375 帧，涉及右前臂与活动袖片或滚边。24 fps 成片不取这些子帧。若做慢放、补帧或运动模糊，应优先复查。检测只覆盖列出的区域和采样时间。

### 复现

在本目录下执行。把 blender 换成本机的可执行文件路径。输出请使用新目录。正式静帧使用 32 采样，短片每帧 6 采样并降噪。不同设备渲染可能有细微差异。

```text
blender -b Nivea_V6.1.blend --disable-autoexec --python-exit-code 1 -P scripts/assets.py
blender -b Nivea_V6.1.blend --disable-autoexec --python-exit-code 1 -P scripts/render60.py -- ../replay/stills --samples 32 --shots hero front back profile bow heart welcome turn joy wing train gaze
blender -b Nivea_V6.1.blend --disable-autoexec --python-exit-code 1 -P scripts/render60.py -- ../replay/movie --width 864 --samples 6
blender -b --factory-startup --python-exit-code 1 -P scripts/encode59.py -- ../replay/movie ../replay/Nivea_6.0.mp4 1 616
```

沿用 V5.4 素材记录。VRoid「おんなのこ１ロング」的眼眶曲线与眼线素材标为 CC0，该说明仅限引用的眼部素材。[原资产记录](https://github.com/GY19A/jev-stage#assets-and-licensing)
