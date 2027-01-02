import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from secondary614 import bake
assert s['Nivea Version']=='6.13'
out=Path(args[1]) if len(args)>1 else root/'data'/'spring'
info=bake(s,quick=True,save=str(out))
patchtext('614_Rebake.py',(Path(__file__).parent/'secondary614.py').read_text(encoding='utf8'))
patchtext('6.14 · Dynamics',"""动画  /  姿态响应
默认叠加在 600 | Six gestures 上，可在 NLA 勾选或静音 614 | Secondary • Inertia。
只切换这一轨就能对比原动作。源曲线保持不变，无需启用自动执行脚本。
新动作应在副本内操作。先静音旧六段与旧叠加轨，放置新的 NLA 片段并设置预览区间，再运行 614_Rebake.py。
使用当前活动 Action 时脚本会把它下推成独立源轨。重算时旧响应轨保留并静音。
骨架自定义属性以 614 开头。参数改后须重新烘焙，原始骨头旋转模式须为 XYZ。
这是控制骨链上的避碰辅助，需手动校正极端动作或未覆盖的部位。
""")
finish(14,'Second-order inertia with capsule contacts, original NLA and a reversible additive track')
