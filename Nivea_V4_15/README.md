# Nivea V4.15 · Perle

打开 `Nivea_V4.15_Perle.blend`，按 Z 选择「材质预览」或「渲染」。贴图已经内嵌。建议先看 `renders/comparison.png` 同机位对照，再看 `renders/weave.png` 的后发扣编纹。

## 面部

在 `Head and hair | connected shell` 的对象属性下展开「自定义属性」。三个参数可分别调回 0。

| 控制 | 默认 | 作用 |
| --- | --- | --- |
| LowerFlicks | 0.88 | 下睫毛与眼尾细线 |
| LidWash | 0.81 | 柔粉眼影 |
| RoseCheek | 0.85 | 颊侧浅腮红 |

在网格数据的形态键中调节 `415 | Soft jaw • 颊线微收`。1 为本版，每侧最大收约 0.72 毫米，0 恢复 V4.14 颊线。下巴高度、眼型、唇形均沿用上版。鼻尖没有新增高光。

`renders/expression.png` 单独演示倾斜镜头、轻抬眉和微张嘴，使用暖色棚灯。它没有写入角色动作。正面微笑、斜侧面与闭眼见 `front.png`、`quarter.png`、`shut.png`。

## 结饰与材质

保留原来 12 处结饰的挂点，为后脑增加独立的 `Blossom | Occipital` 和底托。银白色扁带以六瓣相穿，交叉处有高低差。沿带面布置细密的中国结编线纹理，可在 `415 | Six plaits` 材质中修改。后发上的局部让位保留为形态键。部分旧挂点依靠透明材质保留，实体模式下可能看到它们。

胸衣、立领、袖片、裙里及鞋重新整理了织边、刺绣与材质分区。翼膜、鳞片、角纹和皮肤的明暗层次也做了调整。全身见 `body.png` 与 `rear.png`，局部见 `chest.png`、`waist.png`、`hem.png`、`tail.png`、`wing.png`。

## 保留与复查

- 来源为相邻 V4.14 文件夹的 `Nivea_V4.14_Reunion.blend`，旧工程继续独立保留。199 根骨骼、六段身体动作及脸部动画沿用原版。
- `scripts/verify.py` 对照原工程的 UV、拓扑、骨骼权重、形态键和第 1–616 帧的动作及口型。后发扣的动态穿插另用 `scripts/contacts.py` 抽查第 1、81、169、250、365、460、555、616 帧。发扣底座与发束有意贴合。没有逐帧做全身碰撞检测。
- Blender 5.3.1 可直接打开成品，无需运行脚本。如需从 V4.14 复现，把 scripts 复制到一个新的空目录下，运行下面的命令。输出与 scripts 同级。默认遇到同名工程会停止。

```powershell
blender -b "../Nivea_V4_14/Nivea_V4.14_Reunion.blend" --disable-autoexec --python-exit-code 1 -P scripts/assembly.py
blender -b "Nivea_V4.15_Perle.blend" --disable-autoexec --python-exit-code 1 -P scripts/pictures.py -- final front quarter shut backdetail weave body rear waist
```
