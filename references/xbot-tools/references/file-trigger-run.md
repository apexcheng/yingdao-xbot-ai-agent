# 运行机补跑：按应用名触发

已获运行授权、确认应用及输入可安全重跑后，连接目标运行机，使用影刀运行账号。地址已知不另验机，不预查应用 UUID、忙闲或触发器。在一次 PowerShell 调用中先输出请求号再按控制台应用全名触发，保留该号供断线回查。

    $requestId = [guid]::NewGuid().ToString()
    Write-Output "requestId=$requestId"
    $py = "$env:ProgramFiles\ShadowBot\shadowbot-6.4.14\python310\python.exe"
    & $py "$env:LOCALAPPDATA\ShadowBot\rpa-file-launch\shadowbot-file-run.py" "影刀应用全名" --request-id $requestId

拿到任务 ID 直接[查该轮日志](../../rpa-practices/references/incident-log-investigation.md#在运行机只读查任务)，核对[实际业务结果](../../rpa-practices/references/troubleshooting.md#修复与单轮验收)。`started` 只表示已启动，已有任务 ID 不再查请求或翻任务历史。

用影刀自带 Python，不用 WindowsApps 占位命令。仅解释器路径不存在时定位实际安装版本的 `python310\python.exe`。人工新跑可省略 `--request-id`。

## 仅异常时处理

- **机器忙**：本次没启动，不排队。不改定时，不打断正在跑的任务。
- **确认路径里缺脚本**：从本 Skill 的 scripts/shadowbot-file-run.py 补放同一份文件，核对哈希，再调用。网络、登录或 Python 错误不是缺文件，不覆盖已有脚本。
- **断线、超时或没确认启动**：停止触发，按[异常处理](../guide.md#run-and-inspect-tasks)保留脱敏错误。无任务 ID 时只用原请求号只读回查，不生成新号：

      $py = "$env:ProgramFiles\ShadowBot\shadowbot-6.4.14\python310\python.exe"
      & $py "$env:LOCALAPPDATA\ShadowBot\rpa-file-launch\shadowbot-file-run.py" "同一应用全名" --request-id <原请求UUID> --check-only

  回查仅查原请求对应的任务，不写回执、不清理。未取得请求号、无回执或未查到任务都不补发。发现清理错误时仅处理该请求的残留，不重触发。
- **应用名找不到或重名**：核对控制台里的准确名称及目标，禁止任选一个。仅验证应用名时可以加 --resolve-only，不触发。
