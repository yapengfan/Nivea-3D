# Nivea V5.4 · B′ 正式版

直接打开 [Nivea_V5.4.blend](Nivea_V5.4.blend)。完整角色包含 B′ 眼型和 39 张内嵌贴图，无需另行合并文件。建议使用 Cycles 查看睫线和虹膜。工程使用 Blender 5.3.1 保存。

[全身](renders/rest.png) · [背面](renders/back.png) · [正脸](renders/head.png) · [回眸](renders/glance.png) · [迎宾](renders/greeting.png)

## 眼部与动作

沿用 B′ 的内倾眼眶和分束睫线、V5.3 的紫色虹膜。集合 `07  Eyes | B′` 中的 8 个网格跟随 Head 骨骼。左右眼分别读取头部的 `Stretch | Blink.L` 和 `Stretch | Blink.R`，材质同步调整虹膜 UV 和下睫线显隐。眨眼时间由 `411 | Original eyelid timing` 控制。

| [第 1 帧 · 睁眼](renders/eyes.png) | [第 41 帧 · 过渡](renders/half.png) | [第 42 帧 · 闭眼](renders/blink.png) |
| --- | --- | --- |
| ![睁眼](renders/eyes.png) | ![过渡](renders/half.png) | ![闭眼](renders/blink.png) |

原有六段动作保留在 1–616 帧，24 fps。静谧呼吸、优雅行礼、抚胸致意、双臂迎宾、顾盼回眸和欢喜轻晃分别从第 1、121、217、313、417、521 帧开始。

## 核对与复现

与 V5.3 对比，原有 89 个网格的基础形状、拓扑、UV、权重和形态键保持一致。共 97 个网格，306,434 个三角面，199 根骨骼。[连续性记录](checks/continuity.txt)覆盖原动作的骨骼矩阵、头脸与嘴部变形、五处结饰。[眼部记录](checks/eyes.json)覆盖 616 帧的 22 条眼部驱动及外部贴图校验。仅抽取关键画面做视觉检查。原有深屈肘袖片局部接触仍可能出现。

在本目录运行以下检查。若要复现正式工程，请将 scripts 复制到新的空目录，使用上一版完整的 Nivea_V5.3_B_Preview.blend 作为输入运行 build.py。现有正式文件受覆盖保护。

```powershell
blender -b Nivea_V5.4.blend --disable-autoexec --python-exit-code 1 -P scripts/assets.py -P scripts/verify.py
blender -b Nivea_V5.4.blend --disable-autoexec --python-exit-code 1 -P scripts/continuity.py -- ../Nivea_V5_3/Nivea_V5.3_Iris.blend
```

眼眶曲线与眼线素材来自 VRoid「おんなのこ１ロング」，原资产元数据标为 CC0。此说明仅适用于引用的眼部素材。[来源与许可](https://github.com/GY19A/jev-stage#assets-and-licensing) · [来源版本](https://github.com/GY19A/jev-stage/blob/14168affb0c187441c0fe5fe3e67fbaaa4b6d2cb/static/vrm/anime_girl.vrm)
