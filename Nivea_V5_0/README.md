# Nivea V5.0 · 六段动作展示

用 Blender 5.3.1 打开 **Nivea_V5.0_Nivea.blend**，空格播放。当前相机为 **500 | Nivea • six gestures**。需要固定机位时，在「场景属性 → 相机」中选择原有 **Camera**。数字键盘 0 切换相机视图。检查遮罩、睫毛和发梢时建议用 Cycles 渲染模式和场景灯光，实体模式可能显示材质隐藏的面。

- renders/Nivea_5.0.mp4 为 720 × 960、24 fps、616 帧的 H.264 无声展示，时长约 25.67 秒。
- renders/Nivea_5.0.png 是正面、抚胸与背面的合览。另有 7 张 1080 × 1440 的独立渲染，文件名末尾为帧号。
- 角色沿用 V4.22 的 89 个网格、275,796 个基础三角面和 199 根骨骼。原 6 段肢体动作与眨眼、唇部时序均保留。相机对象和正交画幅共用 1 个新增 Action 下的 2 个插槽，合计 9 个 Action。

## 时间线

| 帧 | 动作 | 相机 |
| --- | --- | --- |
| 1–72 | 静谧呼吸 | 全身正面环移 |
| 73–120 | 静谧呼吸 | 背面发束、翼膜和尾鳞 |
| 121–216 | 优雅行礼 | 全身屈膝、轻微俯视 |
| 217–312 | 抚胸致意 | 胸衣、垂袖和手部近景 |
| 313–416 | 双臂迎宾 | 随手臂展开拉远 |
| 417–520 | 顾盼回眸 | 面部及手势近景 |
| 521–616 | 欢喜轻晃 | 全身收尾，机位回到开头 |

## 继续编辑

- 骨架为 Dragon Girl | Rig，六段动作在非线性动画编辑器中排列。打开视口叠加层可显示骨架和控制物体。
- **421 | Light controls** 的自定义属性分别控制附加着色强度、暗部、视角描边、轮廓光和发丝光带。Strength 置 0 可关闭附加着色，场景灯光仍保留。
- **422 |** 形态键按前臂与袖骨转角避让双手，同步联动滚边。左侧另有小幅下摆修正。V4.22 目录的 contact_check.json 记录 616 个整数帧中 43 组指定区域的检查结果，均未检出相交。尾根、上系带、部分跨区接缝面和归档面未纳入。新动作仍需复查，尤其是大幅抬臂和转腰。肩袖与皮肤交界在极近处仍可见轻微锯齿。
- 38 张贴图内嵌于工程，textures 目录保存未转码的同内容副本，textures.json 列出图像名、尺寸、色彩空间、路径和 SHA-256。若要使用修改后的外部图像，先在工程副本中解包并选择使用当前目录的现有文件，再重载。直接修改外部副本不会自动替换内嵌数据。
- 本版为独立 Blender 角色工程。若只需要修正后的角色和固定机位，可直接使用同级 Nivea_V4_22 工程。

## 重现

在本目录运行以下命令。若未配置命令行 blender，请替换为实际可执行文件路径。构建脚本在目标已存在时会停止，建议在单独的工程副本中操作。输出动画时请使用新的空帧目录，脚本会跳过已有 PNG。

```powershell
blender -b "../Nivea_V4_22/Nivea_V4.22_Motion.blend" --disable-autoexec --python-exit-code 1 -P scripts/build.py
blender -b Nivea_V5.0_Nivea.blend --disable-autoexec --python-exit-code 1 -P scripts/assets.py
blender -b Nivea_V5.0_Nivea.blend --disable-autoexec --python-exit-code 1 -P scripts/continuity.py -- "../Nivea_V4_18/Nivea_V4.18_Filigree.blend"
blender -b Nivea_V5.0_Nivea.blend --disable-autoexec --python-exit-code 1 -P scripts/gallery.py -- stills
blender -b Nivea_V5.0_Nivea.blend --disable-autoexec --python-exit-code 1 -P scripts/preview.py -- frames 1 616 6 720
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/encode.py -- frames preview.mp4
```
