# Nivea V5.3 · Iris

打开 Nivea_V5.3_Iris.blend 即可使用，贴图均已打包。V5.3 包括 V5.2 的全部袖片修正和双手控制。六段原动作共 616 帧，24 fps。建议用 Cycles 渲染预览查看本版材质。

## 快速查看

[全身](renders/rest.png) · [背面](renders/back.png) · [回眸](renders/glance.png) · [招手](renders/greeting.png) · [闭眼](renders/blink.png)

[与 V5.1 的面部对比](renders/portrait_compare.png) · [织物与首饰对比](renders/silk_compare.png)

## 可编辑项

- 头发、龙角、翼膜和龙尾使用 530 | Moonlight 节点组。发束沿原有方向贴图分布高光，Depth 和 Pearl 分别调节阴影和亮带。明暗方向按当前棚拍灯光设定，更换主光方向时可在该组内调整 Window direction 和 Half angle。
- 肌肤通过 530 | Camellia 调整明暗、肤色和双颊过渡。眼角、眼睛开合、虹膜、唇形和表情动画沿用 V5.1。
- 礼服的 530 | Pearl satin、银饰的 Silver filigree 和宝石的 Lavender crystal 分开调整。上衣的 530 | Neckline 属性延续肩带边缘到高领，原 510 | Seam coordinates 属性仍在。
- 姿态模式选 Hand.L 或 Hand.R，骨骼自定义属性 Relax 控制放松，Grip 从半握到松握，双零使用原动作。袖片根据上臂和前臂的局部角度让位。详细操作和检查记录见 V5.2。

## 保留与限制

逐帧比较 V5.1、V5.2 和 V5.3，默认状态下的骨骼矩阵、头脸与嘴部变形、五处结饰的位置和朝向一致，见 checks/continuity.txt。原网格基础形状、拓扑、UV、原贴图文件与已有形态键保留。V5.3 的变化限于材质节点和领口着色属性。

右侧内层袖片仍与手臂共用部分边界，深屈肘时有少量局部重叠。自定义强收握会保留手指间隙。当前没有为任意新动作添加布料模拟。棚拍光下的配色已用前后同机位对比，其他灯光下可独立调整节点。

## 复现

在新的空目录内复制本版 scripts，用 Blender 5.3.1 运行下列命令。输入为完整 V5.2 文件，输出到 scripts 上一级。已有同名工程时脚本默认停止。

```powershell
blender -b ../Nivea_V5_2/Nivea_V5.2_Drape.blend --disable-autoexec --python-exit-code 1 -P scripts/build.py
blender -b Nivea_V5.3_Iris.blend --disable-autoexec --python-exit-code 1 -P scripts/assets.py
blender -b Nivea_V5.3_Iris.blend --disable-autoexec --python-exit-code 1 -P scripts/views.py -- renders head bodice rest glance waist back blink greeting portrait
```

用同一 views.py 在 V5.1 上另行渲染 head、glance、bodice 和 waist，再将该目录传给 ./scripts/compare.ps1 -Before 即可生成对比图。
