# 影刀工具：CLI、应用生命周期与项目诊断

普通开发无需操作客户端。查询状态、操作 Studio、运行或部署时，按[授权边界](../../SKILL.md#项目分析与执行边界)进入对应章节。

新建或补全影刀编码版项目时，按需先阅读 [最小 base 项目骨架与验收说明](references/base-project-skeleton.md)。模板文件仍位于本 Skill 根目录的 `project-template/`，不使用参考文档替代真实项目文件。普通 CLI 账户 / 任务查询无需加载骨架说明。

## Studio 与 CLI 操作

影刀 6.4.14 中，CLI 负责打开应用、同步关闭、发布、版本与正式任务管理。当前 Studio 应用的识别、重载、保存和流程检查走新版 `xbot-bash`。需要直接操作编辑器时先读 [Studio 6.4.14 的命令与验证范围](references/studio-copilot.md)。普通源码、配置与业务分析直接在项目工作区完成。

### Executable

Prefer the stable launcher path:

`C:\Program Files\ShadowBot\shadowbot.shell-cli.exe`

Do not pin commands to versioned directories such as `shadowbot-6.x.x`; ShadowBot updates can change those folders.

### 按需检查与命令帮助

- CLI 连接或服务可用性不明时查 `system health`；涉及模式或任务状态时查 `system state`；需要当前账号身份时查 `auth current`。已掌握所需信息时不重复预检。
- 不熟悉命令或参数时，对目标子命令运行 `-h` 查看当前支持的用法；不要猜 ID、参数或执行顺序。

### Find ShadowBot apps/projects

已核实的项目路径直接复用。只有首次定位源码或身份存疑时核对账号和目录，部署由脚本自行核验。

- 已知 App ID 就跳过搜索。否则用 `console app` 搜索（自主开发 `developed`，订阅 `subscribed`），多条匹配按元数据区分。搜索和详情见同级 `shadowbot-cli` 的「Find ShadowBot apps/projects」。
- 定位已有或新建自主开发应用时，用 `auth current` 的 `userId` 找到 `%LOCALAPPDATA%\ShadowBot\users\<userId>\apps\<appId>\xbot_robot`，核对 `package.json` 的 `uuid` 与目标 App ID 一致。

### Run and inspect tasks

**本次请求或仍有效、适用于本次任务的长期授权允许时，才启动应用或任务。** 修复后需要实跑时，先确认目标应用、输入及重复打款、改库存、重复写入等风险。可以安全重跑就立即调用脚本，不等定时。机器忙时不并跑、不打断其他任务。只读检查或用户明确要求暂不运行时不启动。

正式运行机按应用全名[文件触发](references/file-trigger-run.md)。已有任务 ID 直接[跟进同轮日志](../rpa-practices/references/incident-log-investigation.md#在运行机只读查任务)及实际业务结果，受理或进程结束不能单独证明成功。其他已授权的 CLI 启动场景用 `console task run`，默认同步，仅在明确需要时用 `--async`。单项状态与停止分别查 `console task status -h` 和 `console task stop -h`。

**CLI 触发失败、被拒或结果不明时**，立即停止触发，保留可核实的脱敏错误信息。只读核对是否创建任务、运行状态及原因。确认未创建写「任务未启动」，结果不明写「启动未确认」。继续已授权的排查、修复、静态验证和独立事项。

不得原样重试、改用 GUI、Studio 按钮、直接运行代码或其他接口绕过 CLI，也不得为重试擅自关闭编辑器、切换模式或解除占用。仅在用户另行明确授权每日 API 额度回退且满足 `shadowbot-cli` 全部条件时，才适用该例外。明确禁止 GUI 时无例外。

### Studio operations

仅当前请求或仍有效的授权允许操作 Studio，或已授权部署且发布流程需要时才使用以下命令；不得为普通静态验证自行打开 Studio。这里的 Code Flow 登记不等于编辑 Visual Flow。

新建应用时复用当前版本已核实的命令。ShadowBot 6.3.22 中，`studio create` 新建后同步关闭且不返回 App ID，`studio open` 不带 `--app-id` 时新建并保持 Studio 打开。

打开**已有应用**时，在当前 PowerShell 进程设置 `SWITCH_STUDIO_MCP_CLI_SUPPORT=1`，通过 `studio open -h` 确认支持 `--app-id` 后执行 `studio open --app-id <uuid>`。不要省略 ID，以免误建应用。

当前使用 `xbot-bash app info` 读取 `app.app_id`，核对它与目标项目 `package.json` 的 `uuid` 一致。若当前打开的是其它应用，停止并提示处理。`studio current get` 可用于读取 Studio 状态；在 6.4.14 上，旧的 `studio app get/reload` 会调用已返回 404 的旧接口。

### Runtime modes

The CLI supports `console` and `assistant` mode switching:

```powershell
& 'C:\Program Files\ShadowBot\shadowbot.shell-cli.exe' mode switch --to console
& 'C:\Program Files\ShadowBot\shadowbot.shell-cli.exe' mode switch --to assistant
```

Console-only operations can return `not_supported` in Assistant mode. Check `system state` before switching. Do not use `--force` to switch to Console while a task is running unless the user explicitly wants that interruption/risk.

### 低频配置、UI 与连接排错

涉及影刀配置、窗口 UI 操作或 CLI 本地 REST 连接异常时，按需阅读 [CLI 辅助命令与连接排错](references/cli-auxiliary-commands.md)。

### Safety and modification rules

- Use ordinary project workspace capabilities for source inspection, file operations, project-local commands, and temporary diagnostic or migration scripts. Use this CLI only when a ShadowBot-specific capability is actually needed.
- Treat `console app recycle`, permanent delete, publish, collaborator changes, `config set`, task stop, forced mode switches, and similar state-changing operations as explicit user-intent actions.
- Never invent an app UUID or silently pick the first search result when multiple apps match. Use names and returned metadata to disambiguate.
- Prefer CLI outputs as the source of truth for current ShadowBot app IDs, task state, account state, and supported command parameters.

## 应用开发闭环

| 要求 | 执行 |
| --- | --- |
| 仅 Push | 有改动才提交并推送，完成即停，不部署。 |
| 部署 | 在真实开发目录调用一次下方脚本。有仓库则尝试提交和 Push，无仓库跳过 Git，提交或推送失败仍发布。 |
| Push 并部署 | 同一命令加 `--require-git-push`，无仓库或 Git 失败就停止发布。 |

```powershell
python "$HOME/.agents/skills/shadowbot-development/scripts/deploy_app.py" --project-dir . --update-log "发布说明"
```

改完直接部署时，如有[需检查语法](../../SKILL.md#验证与同步)的文件，在同一次 PowerShell 调用中先执行 `python -m py_compile <待检查文件列表>`，紧接 `if (-not $?) { exit 1 }`，通过才部署。已验且未变的不重查。

部署以**当前完整工作区**为准，已有改动可一并提交和发布，不自动隔离或还原。Git 自动纳入已暂存、已跟踪的改动和未忽略的新增根目录 `.py`。其他新增文件按需逐个加 `--add <相对路径>`，避免临时文件和备份。提交说明默认取发布说明，需要区分才加 `--commit-message`。

以脚本结果判定[部署是否完成](../../SKILL.md#验证与同步)，不重复手查。Git 与发布都成功时一句话即可。跳过、失败或结果未确认时，分别说清 Git 和发布结果。部署不含运行，另有授权且确需实跑才按[运行与验收](#run-and-inspect-tasks)执行。

### 仅排障时查阅

- 脚本先查任务、账号、应用与开发目录，拒绝 `_Release` 和其他副本。Studio 已开时检查目标及未保存改动。仓库状态不明时停止。
- 仅部署时自动同步 Code Flow。根目录 `.py`（排除 `__init__.py` 和 `package.py`）与登记集合不同时才同步并编译这些流程，不受 Git 忽略规则影响。`--add` 和 `untracked_skipped` 只涉及 Git。
- 无改动不做空提交，有仓库正常执行一次正式 Push。`git_skipped` 表示跳过 Git，`git_error` 标明 Git 失败原因，已有提交及流程登记保留。
- 发布前重查占用与编辑器状态，重载、保存编译、同步关闭、发布并比对线上版本 ID。失败（`status=failed`）、超时或结果不明时，仅查未确认环节，不盲目重发。仅连接异常时按需查 `system health`。

### 新建与复制应用

见[最小骨架](references/base-project-skeleton.md)及[启动与复制案例](references/app-lifecycle-cases.md)。未经发布运行验证，不假定 Code Flow 可直接作为 `startup`。

## 项目诊断

排查应用文件损坏、Sigstore 校验失败、Flow 重名时，按需阅读 [项目诊断](references/project-diagnostics.md)。部署校验报告 `__init__` 或 `package` 残留时，见 [自带 Python 文件误登记](references/project-diagnostics.md#5-自带-python-文件误登记为-code-flow)。普通业务代码问题不触发该流程。
