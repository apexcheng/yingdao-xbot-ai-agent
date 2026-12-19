# 影刀工具：CLI、应用生命周期与项目诊断

Operate ShadowBot/Yingdao Studio editor (xbot-bash) and CLI, inspect apps or flows, develop and publish xbot Code apps, synchronize flows, and diagnose project metadata and Sigstore problems. Read only the task-relevant section; execution, publication, and repair require the user's explicit intent.

本专题汇总影刀工具与项目级操作，**不是普通代码开发任务的默认执行清单**。默认仅编写代码和静态检查；任务目标需要查询影刀状态、运行、部署或操作 Studio 时，按需进入对应章节，涉及写入、发布、启动任务等操作必须有本次或仍有效且适用的长期授权。Visual Flow 编辑及市场指令 / 项目 Python 包安装默认交由用户；职责边界以全局影刀开发规则为准。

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

已有可信项目路径或 App ID 时直接使用。需要发现时用 `console app` 搜索（自主开发应用为 `--app-type developed`，订阅应用为 `subscribed`）；以返回的 `appId` 为准，多条匹配时核对元数据，再根据当前子命令帮助查看详情或定位项目目录。

定位本机自主开发应用的源码时，用 `auth current` 获取当前 `userId`，查找 `%LOCALAPPDATA%\ShadowBot\users\<userId>\apps\<appId>\xbot_robot`。读取该目录的 `package.json`，确认 `uuid` 与目标 `appId` 一致后再使用。此步骤适用于已有应用及刚创建的应用。搜索和详情命令见独立 `shadowbot-cli` 的「Find ShadowBot apps/projects」。

### Run and inspect tasks

**本次请求或仍有效、适用于本次任务的长期授权允许时，才启动应用或任务。** 修复后必须实跑才能验收的，先核对目标运行机、应用及适用版本、输入、运行状态和重复执行风险。确认机器空闲且可以安全重跑，就直接触发并核对实际业务结果，不等定时，不把受理或进程结束当作验收通过。机器正在处理冲突任务时不并跑、不擅自中止；若有重复打款、重复写入等实质风险，先查证并按风险边界处理。运行不是只读检查；仅查日志、配置、字段、凭证，或用户明确要求暂不运行时，不启动任务。

正式运行机按应用名补跑走 [运行机文件触发](references/file-trigger-run.md)，由脚本判忙并留请求 ID；不在开发机补跑。其他已授权的 CLI 启动场景用 `console task run`，默认同步，仅在明确需要时用 `--async`。查历史和日志见 [专项日志查证](../rpa-practices/references/incident-log-investigation.md)；单项状态与停止用 `console task status -h` 和 `console task stop -h`。启动拒绝或结果不明时，不改走另一入口绕过。

项目任务触发失败时，按 [项目执行边界](../../SKILL.md#项目分析与执行边界) 停止触发、核实状态及原因并继续未受阻的工作。

### Studio operations

仅当前请求或仍有效的授权允许操作 Studio，或已授权部署且发布流程需要时才使用以下命令；不得为普通静态验证自行打开 Studio。这里的 Code Flow 登记不等于编辑 Visual Flow。

ShadowBot 6.3.22 已验证：`studio create` **新建**应用后同步关闭，且不返回 App ID；`studio open` **不带 `--app-id`** 时新建应用并保持 Studio 打开。要打开**已有应用**，在当前 PowerShell 进程设置 `SWITCH_STUDIO_MCP_CLI_SUPPORT=1`，通过 `studio open -h` 确认支持 `--app-id` 后执行 `studio open --app-id <uuid>`。不同版本先以当前 CLI 帮助为准，不要把不带 ID 的 `studio open` 误用为打开已有项目。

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

**仅本次请求或仍有效且适用于本次任务的长期授权允许部署时执行本节发布流程。**普通开发任务未获部署授权时，完成代码与必要验证即交付，不自行启动 Studio、登记 Flow、同步或发布。按需读取全局影刀开发规则与相关正式知识；CLI 操作按上方章节及本机帮助执行。新建应用及模板合并步骤见 [最小 base 项目骨架](references/base-project-skeleton.md)。

市场指令或依赖未安装时的编码与交付边界，遵守全局影刀开发规则中“xbot 与知识库”的规则；不将安装排查提前为编码前置步骤。

1. 用户说 **“push”** 时，Agent 正常调用 Git 完成 commit 和 push，不运行影刀部署。用户说 **“部署”** 时，在 PowerShell 中只执行一次 `python "$HOME/.agents/skills/shadowbot-development/scripts/deploy_app.py" --project-dir <项目目录> --commit-message "<提交说明>" --update-log "<发布说明>"`。用户明确说 **“push 并部署”** 时，在同一次调用中加 `--require-git-push`。脚本负责必要的 Code Flow 元数据登记，尝试 Git 提交和 push，再根据第 3 项决定是否进入 Studio 重载、保存、同步、发布及线上版本校验。**不编辑 Visual Flow，不自动执行发布后的业务任务**。Agent 不再单独调用 Git、同步、发布和版本查询。
   **部署内容以当前项目工作区的完整代码状态为准。** 用户明确要求部署时，不因存在其他已完成但尚未提交的代码修改而自动 stash、隔离、恢复或拆分部署范围；这些已有修改允许随本次部署一起提交、push、同步和发布。只需避免把明显的临时文件、备份文件等无关新增文件纳入提交。
2. Code Flow 登记依据项目根目录现有的 `*.py` 文件，排除 `__init__.py` 和 `package.py`，不按 Git 忽略规则过滤。Git 提交包含已有暂存内容、已跟踪文件的改动和未被忽略的新增根目录 `.py`。项目根目录的 `config.py` 若被跟踪、已暂存或尚未被 Git 忽略，脚本会在暂存前停止 Git 提交与推送。其它未被忽略的新增文件默认不提交，需在同一次部署命令中通过可重复的 `--add <相对路径>` 明确纳入。`untracked_skipped` 和 `--add` 只描述 Git 部分。`--commit-message` 可指定 Git 提交信息，不传时用发布说明生成。无改动不产生空提交。
3. 无 Git 仓库的项目，单说 **“部署”** 时跳过全部 Git 步骤（`git_skipped=true`），正常登记 Code Flow、同步和发布；不为发布而初始化仓库。已有 Git 仓库的项目，脚本在变更 Code Flow 前及推送前，按 Git 配置试算推送目标并检查待推送历史。涉及根目录 `config.py` 时报告提交 ID 并停止部署，由用户决定处理方式；无法确定推送目标或检查范围时也停止部署。新分支保守检查完整分支历史。检查需要 Git、可访问的远程仓库和可确定的推送目标。历史检查通过后的其他 Git 操作失败，单说 **“部署”** 时记录 `git_error` 并继续影刀发布，即使发布成功也须报告 Git 失败原因及已知的本地提交。**“push 并部署”** 使用 `--require-git-push`，无仓库或 Git 失败就停止后续 Studio 同步与影刀发布。已完成的本地提交和 Code Flow 登记会保留。影刀同步、发布或线上版本校验失败时同样返回 `status=failed` 和非零退出码。新版本通过线上 `versionId` 校验后返回 `status=success`。汇报时按 `git_skipped`、`git_pushed` 和 `git_commit` 说明 Git 结果。若 Git 已推送但影刀发布失败，报告部分完成。
4. 仅保留 `deploy_app.py` 一个部署脚本。脚本先核对登录账号对应的开发目录、影刀任务状态和已打开应用的保存状态，再变更 Code Flow 或推送 Git。`_Release` 和其它副本不能用来发起部署。到发布阶段，经 `xbot-bash` 重核目标应用及保存状态、从磁盘重载并保存编译，再用 CLI 同步关闭、发布并核对线上版本 ID。
5. 脚本成功后 Agent **无需再次调用 `console app versions` 重复校验版本**；记录版本和 Git 提交信息。线上 `versionId` 变化不等于业务运行正确；已获运行授权且需要实跑验收时，按「Run and inspect tasks」确认安全条件后立即实跑并核对业务结果，不要求用户再次授权同一次已获授权的运行。未获运行授权时明确实际验收限制。
6. 未经发布运行验证，不得假定 Code flow 可以直接作为应用的 `startup`；历史实验和验证边界见 [应用生命周期特殊案例](references/app-lifecycle-cases.md)。整应用复制的已知限制也在该参考文档中。

## 项目诊断

排查应用文件损坏、Sigstore 校验失败、Flow 重名时，按需阅读 [项目诊断](references/project-diagnostics.md)。部署校验报告 `__init__` 或 `package` 残留时，见 [自带 Python 文件误登记](references/project-diagnostics.md#5-自带-python-文件误登记为-code-flow)。普通业务代码问题不触发该流程。
