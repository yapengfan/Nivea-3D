# 制作脚本

使用 Blender 5.3.1、外部 Python 3.12 和 NumPy、Pillow、SciPy、xatlas、Shapely。制作环境中的 xatlas 为 0.0.11。启动器使用一个新的空目录，中间文件和过程版本都保存在该目录中。建议预留 6 GB 以上临时空间。

## 从 V6.10 重建主工程

下载 [Nivea_V6.10.blend](https://github.com/yapengfan/Nivea-3D/releases/download/v6.10/Nivea_V6.10.blend)。在 scripts 目录运行以下命令，按本机实际路径指定 Blender 和输入。

    python rebuild615.py --blender blender --input Nivea_V6.10.blend --out build

这条路线使用最终的微笑与虹膜，依次运行面部、织物、银发与翼膜、动态轨道和部件开关制作脚本。生成的主工程已经打包贴图。构建机的路径、压缩方式和浮点计算会导致文件摘要不同。compact615.py 仅用于发布阶段的无损压缩与旧路径清理，常规编辑可跳过。

## 从正式版制作整模移植包

从仓库检出完整工程，保留与 .blend 同级的 textures 文件夹。以下命令复用 V6.15 工程，在独立工作目录生成 GLB 和纹理。可在支持 OptiX 的机器上追加 --optix。

    python rebuild615.py --blender blender --input ../Nivea_V6.15.blend --out portable --transfer-only

1. stage615 和 sample615 采集绑定姿态、骨骼和六段动作实际求值后的顶点。
2. pack615、islands615 和 coverage615 独立展开四套 UV0，分离微小交叠，检查像素覆盖。
3. bake615 和 maps615 在临时场景中提取底色、镂空和材质参数，填充边缘以减轻远景杂色。
4. weights615 用六段动作的轨迹选取四个骨骼影响。deform615 生成蒙皮后的差异修正和眼部变形。
5. gltf615 将网格、姿态、修正、贴图和形象来源写入 GLB。readback615 和 clips615 用 Blender 重新导入、出图、切换片段并抽查位置。

手动切换导入的动画时，确保骨骼和多个网格的形态键选择同一个片段。改变原模型的对象名、节点标签、眼睑拓扑或时间范围后，应先更新脚本中的映射。打开正式工程无需安装上述 Python 依赖。
