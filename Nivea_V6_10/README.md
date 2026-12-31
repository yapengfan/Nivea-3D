# Nivea V6.10 · 肩背修复与身体移植包

在 Blender 5.3.1 中打开 [完整角色](Nivea_V6.10.blend)。52 张图像已经打包。第 1–616 帧为六段动作，24 fps。已包含 [V6.9 眼周修复](history/eyes69/README.md)。

[背部修复前后](renders/Nivea_back_compare.png) · [正常后视](renders/Nivea_back.png) · [斜后方](renders/Nivea_turn.png) · [正面](renders/Nivea_front.png) · [GLB 回读](renders/GLB_skin.png) · [移植用法](transfer/README.md)

## 背部

修复了后领到后腰的灰紫斑驳、肩膀矩形色差和颈下黑缝。在原四个边界顶点上补一个四边面，完整角色增加两个三角面，未移动原顶点。原来 97 个其他网格、原始 UV、眼周修复、权重和骨架动作保留。主体材质增加一个基于静止姿势的背部 UV 层和区域遮罩，随形变移动。肩背检查图临时隐藏了头部、长发、双翼等遮挡物，工程中保留完整角色。

- `6100 | Back` 组控制局部覆盖、丝线起伏、银边和皮肤色调，材质预览和最终渲染使用同一套背部纹样。
- `textures/Back_Pearl_and_Petal.png` 为 2K 底色。它只适用于 `6100 | Dorsal silk` 这套局部 UV。
- `textures/Back_Height_Skin_Silver.png` 采用非颜色数据。R 为起伏，G 为皮肤遮罩，B 为银线。切勿接到法线输入。
- 原有 `Source_Color_4K.jpg` 保留为素材。单独使用它会丢失后续的清理、配色、刺绣和背部修复。

## 移植时的噪点

在 V6.9 身体主网格上用 Blender 自带导出器直接导出 GLB，导出的 14 个材质条目中，有 9 个没有基础色纹理引用。其中有常量色和透明归档材质，也有依赖节点、遮罩和多套 UV 的肩臂、后领和胸衣。详见 [直接导出记录](checks/direct_V69.json)。原来的肩臂和荷叶袖也有共用 UV 的部分，旧图上的斑块和相邻纹样有可能被保留下来。

这次将身体相关部件按新的单层 UV0 排布，烘焙独立于镜头和灯光的颜色、粗糙度与金属度。先逐件扩边 6 像素，最后统一填满空白，压低缩小贴图时的边缘污染。导出的身体样件用一套标准材质，不依赖原工程的几何属性、节点组或 Blender 着色器。

## 检查与使用范围

完整工程在 10 个时间点检查了背部 UV 和形变，在 [核验记录](checks/checked.json) 中可查。199 根骨骼，98 个可见角色网格，当前可见角色合计 170,443 个三角面。移植样件单独统计，无需叠到主工程上。

已回读 GLB 并对照渲染。不同软件的高光、阴影、色彩管理和双面布料仍有差异。没有特定游戏的移植文件、导入设置或故障截图，无法把所有噪点都归到同一个原因。

## 制作脚本

`scripts/verify610.py` 可在主工程的 Blender 后台进程中作只读检查。背部重建脚本 `paint610.py` 和 `build610.py` 用于独立版本目录和指定 V6.9 基线，脚本会阻止覆盖现成主工程。移植包可以用 `scripts/Rebuild-Body.ps1` 在新的空路径重新生成，参数为 Blender 可执行文件、Python 可执行文件和不存在的输出目录。Python 依赖版本列在脚本头部。

## 核验命令

在完整仓库的根目录使用 Blender 5.3.1 运行下面的命令。脚本会核对内嵌贴图与独立纹理、网格、骨骼及动作，更新 `checks/checked.json`。单独使用 Blender 工程不需要运行任何脚本。

```sh
blender --background --factory-startup --disable-autoexec Nivea_V6_10/Nivea_V6.10.blend --python-exit-code 1 -P Nivea_V6_10/scripts/verify610.py
```

`checks/checked.json` 中的 `sha256` 对应公开的 Blender 文件，`source` 对应本地制作使用的 V6.9 中间工程。该中间工程没有单独发布。重建移植包从 V6.10 开始，无需旧工程。
