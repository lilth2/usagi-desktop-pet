# 吉伊卡哇桌宠 · 1.02 新素材版

沿用现有 PyQt5 桌宠，全部运行照片已切换到用户提供的戴帽新图。用户后续授权移除白背景；根目录原始 JPG 与 resource/originals 副本均保留。新的透明抠图、运行副本和身体图集分目录管理。

## 启动与安装

Windows 新安装包：`deliverables/1.02-new-art/windows/ChiikawaPet-Windows-1.02-Setup.exe`。
本机便携程序：`deliverables/1.02-new-art/bin/ChiikawaPet.exe`。不覆盖历史 dist 与旧安装包。
源码：`.venv/Scripts/python.exe desktop_pet.py`；两个历史 BAT 启动器继续指向同一个源码入口。
安装包自带 Python、Qt 与素材，正常使用不联网、不需要 API 密钥。中文说明随安装提供。

本版 macOS 构建配置已更新到相同新资源，但是否实际构建、启动通过，必须以本版报告为准；历史 1.01 通过记录不能认证 1.02。

## 保留的交互

- 单击：等待系统双击判定，显示爱心、身体互动和“收到你的摸摸啦。”
- 双击：遍历清单中的全部新图，同轮不重复，下一轮避开上一张；同时显示独立进度的关怀语。
- 拖拽：抓起时缩小、松手恢复；放下位置成为左右各30像素的散步中心。
- 右键：散步/关怀开关、一句暖心话、陪伴与时间设置、退出。菜单头像使用当前新图。
- 动画：保留仅整图、整图＋身体、减少动画三种模式；新图集按新照片重新定义局部区域，脸、帽子和道具受保护。不补画被遮住的身体；仅站立姿势有轻量双脚交替。
- 本地关怀：连续使用约30分钟提醒休息；空闲5分钟或休眠长间隔重置。只读取输入空闲时间，不读取按键、聊天内容。
- 气泡：跟随、边缘避让、约8秒隐藏、长文滚动、不抢焦点。关闭不换图、不推进文案、不重置周期。

项目当前没有自由 AI 聊天、语音、托盘、开机启动、用户缩放或鼠标穿透开关。不要把这些计划项标为已有功能。

## 时间规则

问候：06:00–11:00早上、11:00–14:00中午、14:00–18:00下午、18:00–06:00晚上。
默认每5分钟换图并发送问候；原创主文案与辅助文案交替，双击文案独立计数。睡眠/免打扰延后自动问候，重要关怀仍可显示；唤醒不补发错过轮次。

启动外观：12:30–14:00与23:00–06:00为睡觉，18:00–23:00为深夜，其余为普通。包含开始、不包含结束。此规则只选择启动图片；启动后双击及周期轮播遍历所有新图，不恢复历史时段限制。自动睡眠免打扰按当前时间判断，与手动选择的图片ID分开。

四条原创问候原文与自定义文案不变，配置路径和内部字段保持兼容。保存前备份，未知字段/历史不删除。

## 素材加载与复现

`resource/runtime/manifest.json` 是唯一角色清单；`character_assets.py` 校验并解析。IDs继续使用语义名称以兼容旧设置，但条目数量不写死为7。缺文件明确报错，不搜索旧素材目录。

- `resource/originals/`：原始 JPG 副本，不打包、不提交。
- `resource/cutouts/`：内置图像工具输出的透明 PNG，原图不覆盖。
- `resource/runtime/`：唯一打包目录，320画布、头宽约140、接触面y=280，含本版PNG、图标、清单与动画图集。
- `resource/animation_sources/`：本版局部网格定义与来源哈希。
- `assets/chiikawa/processed/`、`costume.py`：历史备份，不再被运行入口导入或打包。

复现注册与烘焙：
```
.venv/Scripts/python.exe -m tools.prepare_resource_art
.venv/Scripts/python.exe -m tools.bake_resource_animation
.venv/Scripts/python.exe -m unittest discover -s tests -v
```
新图片已戴帽，不再叠加旧帽。新增图片应在清单中登记分类，并为生成运行副本补充实测头部边界；身体动作需单独检查，不套用旧图集。

Windows 构建用 `build.ps1`，安装向导用 `packaging/windows.iss`。macOS 用 `packaging/build_macos.sh x86_64` 或 `arm64`；均只包含 resource/runtime。输出全部位于独立的 `deliverables/1.02-new-art/`。

当前图集来源哈希必须与新PNG一致，否则停用不匹配图集、明确提示并保留整图动画。原生运行只依赖 PyQt5，Pillow/NumPy只用于开发烘焙。

## 验证与历史

[新图、边缘与身体动画预览](docs/resource-refresh/index.html)，[新图清单](docs/resource-refresh/inventory.json)。完整回归与限制见同目录验收报告。多显示器、真实休眠和macOS不能用Windows的结果冒充通过。

旧版本报告保留在 docs/chiikawa、docs/body-animation、docs/v1.01 与 docs/christmas，均为历史记录。
基于 ruochengwu/usagi-desktop-pet 修改；用户仓库与项目历史保持。
