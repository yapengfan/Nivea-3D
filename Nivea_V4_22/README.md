# Nivea V4.22 · Motion

打开 **Nivea_V4.22_Motion.blend**，按空格播放。保留 V4.21 的灯光、动作节奏和材质。参考 renders/sleeve_comparison.png 左右两列，分别是 V4.21 与 V4.22 在第 169、266、465 帧的同机位结果。

## 可编辑修正

- 左侧修改 Dress | side cascade.L，右侧修改 GPT_Body_Hair_Costume 中的袖布区域。搜索以 422 | 开头的形态键。
- 两侧 Sleeve • bow 和 Sleeve • across 根据前臂和袖骨的局部旋转避开手腕。左侧另有 Train ease.L，默认值 1，轻微错开下摆。
- 两条 417 | Piping • cascade 滚边各自跟随对应布料。共 5 个布片形态键和 5 个同步滚边形态键。原骨架、原权重、基础顶点与 UV 保留。

## 616 帧穿插记录

contact_before.json 是 V4.19 上的几何基线，V4.20 与 V4.21 延续了相同的基础网格和运动。contact_check.json 是 V4.22 实测。下面按部位列出检测到三角面相交的帧数。同一帧可以出现在多行。

| 检测对 | 修正前 | 修正后 |
| --- | ---: | ---: |
| 左手与左侧垂袖 | 98 | 0 |
| 右手与右侧垂袖 | 119 | 0 |
| 左手与左滚边 | 70 | 0 |
| 右手与右滚边 | 80 | 0 |
| 左侧垂袖与裙片 | 54 | 0 |
| 左滚边与裙片 | 66 | 0 |

另 37 组在这两次检查中均为零。脚本以每个整数帧求值后的世界坐标三角面做 BVH 检查，排除了尾根、上系带、跨分区的接缝面与归档腰饰面。接触可能被遮挡，结果仅覆盖列明的 43 组和当前动作。新增动作、帧间运动和未纳入的接触区域需要另查。

## 复现

在该目录下使用 Blender 5.3.1。构建脚本在目标已存在时会停止，建议在工作副本内重建。

```powershell
blender -b "../Nivea_V4_21/Nivea_V4.21_Aurora.blend" --disable-autoexec --python-exit-code 1 -P scripts/build.py
blender -b "Nivea_V4.22_Motion.blend" --disable-autoexec --python-exit-code 1 -P scripts/clearance.py -- contact_recheck.json
blender -b "Nivea_V4.22_Motion.blend" --disable-autoexec --python-exit-code 1 -P scripts/review.py -- renders
```
