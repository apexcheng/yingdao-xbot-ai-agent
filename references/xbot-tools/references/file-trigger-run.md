# 运行机补跑：按应用名触发

**正常路径：连到已授权的目标运行机 → 直接调用本机脚本。** 人已在运行机上就直接调用。用该机的影刀运行账号，传影刀控制台的应用全名；不要在开发机试跑正式应用。

Agent 先生成并保留请求 UUID，再执行。不单独查应用 UUID、忙闲或触发器，由脚本处理：

    $py = "$env:ProgramFiles\ShadowBot\shadowbot-6.4.14\python310\python.exe"
    & $py "$env:LOCALAPPDATA\ShadowBot\rpa-file-launch\shadowbot-file-run.py" "影刀应用全名" --request-id <请求UUID>

用影刀自带 Python，不用 WindowsApps 的 python 商店占位命令。影刀版本更换后，仅在上面的解释器路径不存在时定位实际安装版本的 python310\python.exe。手动新跑可省略 --request-id，由脚本生成。返回任务 ID 后查最终结果和业务产出，started 只表示已启动。

## 仅异常时处理

- **机器忙**：本次没启动，不排队。不改定时，不打断正在跑的任务。
- **确认路径里缺脚本**：从本 Skill 的 scripts/shadowbot-file-run.py 补放同一份文件，核对哈希，再调用。网络、登录或 Python 错误不是缺文件，不覆盖已有脚本。
- **断线、超时或没确认启动**：不补发。只用原请求 ID 回查：

      & $py "$env:LOCALAPPDATA\ShadowBot\rpa-file-launch\shadowbot-file-run.py" "同一应用全名" --request-id <原请求UUID> --check-only

  无回执或未查到任务不等于可以重发。找到清理错误时只处理该请求的残留，不重触发。
- **应用名找不到或重名**：核对控制台里的准确名称及目标，禁止任选一个。仅验证应用名时可以加 --resolve-only，不触发。