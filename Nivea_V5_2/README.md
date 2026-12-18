# Nivea V5.2 · Drape

从 V5.1 Silk 继续。打开 Nivea_V5.2_Drape.blend，在 1–616 帧可以播放原来的六段动作。文件保留 89 个网格、199 根骨骼、275,796 个基础三角面和 38 张内嵌贴图。

## 手和荷叶袖

选中 Dragon Girl | Rig，进入姿态模式，选 Hand.L 或 Hand.R，在骨骼属性的自定义属性里调整。两个数值均为 0 时沿用原手指动作。Relax 调到 1 使手指松弛。Grip 为 0.5 时半握，为 1 时拇指和食指靠拢，保留掌心空间。左右手可以分别打关键帧。需要单独编辑各指时先把对应手的两个值设为 0。

指腹修正位于两只手的 520 | Fingertip cushion 形态键。袖片的 7 个姿态修正读取前臂和上臂的局部角度，滚边同步跟随。右边保留 35 个与原模型共用的缝合顶点，另用 520 | Cord seat.R 将滚边移向布侧。

- [左右手三种状态](renders/hands.png) 单独显示手和指甲，便于看清指节。手腕连接处在整身模型中保留。
- [袖片前后对比](renders/elbows.png) 第 235、435、438 帧。
- [招手全身](renders/greeting.png)

## 检查范围

对原有动作的 616 个整数帧分别筛查主裙、腿、尾巴、手、垂饰等选定组合，以及腕带、袖口、滚边的组合。三个筛查文件 clearance.json、wrist.json、opening.json 未记录相交。各自包含的对象与排除区域见 scripts。没有检查所有网格的任意两两组合，手部控制器的自定义动画另需逐姿势检查。

长袖片与前臂另做 13 帧抽查。下表是累计相交三角形对数，包含共边、滚边和遮挡接触，不能直接等同于可见穿模次数。右侧在深屈肘时仍有局部接触，尤其要关注第 231–266 帧。维持原缝合点，未删除手臂或衣物面片。

| 区域 | V5.1 | V5.2 |
| --- | ---: | ---: |
| 左袖片 | 63 | 0 |
| 左滚边 | 36 | 0 |
| 右袖片 | 316 | 225 |
| 右滚边 | 1850 | 1046 |

## 复现

用 Blender 5.3.1。将 scripts 复制到新的空目录，在该目录中运行下列命令，使用 V5.1 原文件的真实路径。脚本会在 scripts 的上级目录写入新工程，默认拒绝同名覆盖。

```powershell
blender -b ../Nivea_V5_1/Nivea_V5.1_Silk.blend --disable-autoexec --python-exit-code 1 -P scripts/build.py
blender -b Nivea_V5.2_Drape.blend --disable-autoexec --python-exit-code 1 -P scripts/assets.py
blender -b Nivea_V5.2_Drape.blend --disable-autoexec --python-exit-code 1 -P scripts/views.py -- renders cross heart2 turn2 turn3 greeting
blender -b Nivea_V5.2_Drape.blend --disable-autoexec --python-exit-code 1 -P scripts/hand_views.py
./scripts/hands.ps1
```

同机位对照可用 views.py 在 V5.1 上输出 cross、turn2、turn3 至单独目录，再将该目录传给 ./scripts/compare.ps1 -Before。
