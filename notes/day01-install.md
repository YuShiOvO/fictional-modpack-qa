# Day 01 实测记录：INST 安装启动（INST-01~03）

> 用法：执行时顺手填；不确定就写“不确定”或空着，不要猜。原始日志/截图先放本地私有位置，发到公开仓库前必须脱敏。

## 本次环境是否改动

- 日期：2026-12-25（开始时间：2026-12-25 16:29:08）
- 是否改过启动器/模组/配置：否 
- 测试世界名：QA-SP-01
- 启动器名称/版本：PCL2 正式版 2.13.1.1 (408.50)
- 实测运行时：Java 21.0.3 (Microsoft) / Windows 11 amd64 / Forge 47.4.23 / MC 1.20.1

## INST-01 现有实例冷启动进入主菜单

- 状态：通过
- 点击启动后发生了什么：
- 点击启动按钮进程成功启动，在加载界面后成功进入主菜单并正常渲染背景图片，显示整合包名称：【虚饰作品】 355个模组已加载 Minecraft1.20.1 Forge 47.4.23
- 大约多久看到可交互主菜单：2分04秒
- 是否出现崩溃窗口/致命错误弹窗/无响应：否
- 非致命警告或肉眼可见的异常：否
- 是否产生 crash-report：无

## INST-02 新建 QA-SP-01 并首次进入

- 状态：通过
- 创建到可操作大约多久：0分 44秒
- 进入后画面/界面是否可交互，按 Esc 能否打开并返回：通过
- 是否出现崩溃、卡死、致命弹窗、其他异常：无
- 是否看到世界列表中有 QA-SP-01：有
- 是否产生 crash-report：无

## INST-03 正常退出并重启回到同一测试世界

- 状态：通过
- 重启到主菜单约 53 秒；世界列表 QA-SP-01：可见；提示：无
- 重进后 Esc 可开/关：是；可移动：是；异常：无
- 保存并退出到标题界面：正常
- crash-report：无
- 日志：_raw\2026-12-25\inst03-latest.log 已另存：是


## 日志核验记录

- 运行时：Java 21.0.3 (Microsoft)，Windows 11 amd64，Forge 47.4.23，MC 1.20.1
- 模组数三个来源：mods 根目录 334 个 jar（另有「可选mod」子文件夹 2 个 jar，加载列表中未见）；日志 Puzzles Lib 列出 Loading 354 mods；主菜单显示 355 个模组已加载。口径不同，并列记录。
- crash-report：实例下没有 crash-reports 目录，本次未生成崩溃报告。
- 退出时日志异常：16:39:43 ModernUI 输出 WARN 堆栈（IllegalStateException: Handler ... sending message to a Handler on a dead thread，经 FancyMenu/FastQuit）；随后存档保存成功、正常退出、无 crash-report。属非致命观察项，不影响 INST-01/02 通过；INST-03（17:10 退出）未复现；20:49 查看任务书那次（21:13 退出）又出现 2 次（21:13:28、21:13:30）。累计 4 次退出中 3 次出现（21:51 查看任务书/做 QUEST 那次运行于 22:05:54 又复现 1 次），为退出阶段关停噪音，不影响正常退出，继续观察是否稳定复现。
- INST-03 其他日志观察：① 17:09:20 进入世界时出现 1 次 `Can't keep up! ... 2663ms or 53 ticks behind`（单机内置服务端卡顿警告，未影响操作，留作 PERF 线索）；② `Embeddium-MixinTaintDetector` 提示 oculus 修改了 Embeddium 类（非致命，留作 COMPAT 留意）。
- 20:49 查看任务书那次运行的观察（`recon1`，非正式用例）：① IMBlocker 输出 6 次 WARN `IM state inconsistent! state=true, im=false`（21:02–21:06），留作 COMPAT-01 线索；② FTB Backups 备份线程在 21:00:03 运行，提示部分模组维度（the_sift、twilight_forest 等）尚无 region 文件夹（未去过该维度时的正常现象，留作 SAVE-03 线索）；③ 正常保存退出（`成功保存“QA-SP-01”`），无 crash-reports。


## 证据清单（原始材料仅本地保存，不进公开仓库）

- [√] INST-01/02 日志另存：`_raw\2026-12-25\inst01-02-latest.log`
- [√] INST-03 日志另存：`_raw\2026-12-25\inst03-latest.log`
- [√] 20:49 查看任务书运行日志另存：`_raw\2026-12-25\recon1-quest-latest.log`
- [√] `crash-reports/` 检查：实例下无该目录，INST-01~03 均未生成崩溃报告
- [√] 如需截图：已避开或打码用户名、系统路径、账号信息（不强制截游戏画面）

## 回传格式（可直接粘贴回复）

```text
INST-01：通过；到主菜单约 124 秒；异常：无
INST-02：通过；创建到进入约 44 秒；异常：无
crash-report：无
日志：已附 latest.log
```
