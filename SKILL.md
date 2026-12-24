---
name: shadowbot-development
description: Windows 影刀 xbot／编码版 RPA 定位、新建、开发、网页探测、WPS、审查、日志诊断、Studio、CLI、部署与补跑。普通 Python、网页和工作簿任务无需加载。
---

# Windows 影刀 xbot 开发

## 开始任务

在真实项目工作区操作。简单改动只读本入口和目标代码，复用可信路径、定位依据和未变规则。按需查直接调用、相关 PRD 或对应章节，缺少依据才查[案例](reference-projects/README.md)。普通开发不例行查 Git 状态和差异。

## 项目分析与执行边界

- 开发、Studio 操作、部署和运行分别按当前或有效长期授权执行。只读或暂不运行时不触发。未经明确要求不启动影刀主程序。业务代码只用已有元素库名称，禁止创建、改写或格式化 `selectorsV2.xml`。可视化编辑、元素库调整和依赖安装由用户处理。
- 开发机调试和探测，不试跑正式任务。Windows DevSpace 探测用 `browser-control`，本机 Codex 用原生浏览器，其他环境按当地规则。开发检查无需导入 xbot 或启动 WPS。

## 代码实现

- `run.py` 保留 `main(args)`，顶层导入，按业务顺序执行。取数返回真实结果、传播技术异常。空值、重复、停止和跳过由业务决定，只保留业务和 API 契约需要的保护。
- 疑难取舍查[编码标准](references/code-quality/references/coding-style.md)，比较、精简或审查时见[代码质量](references/code-quality/guide.md)。新增根目录 `.py` 前，核对去掉后缀的文件名与 `package.json` 中已有流程名称不冲突。

## xbot 与知识库

复用可靠依据。API 存疑直查正式正文，找不到位置再用[导航](llms.txt)或 [QMD](README.md#查找知识与使用工具)。库中缺失才查源码，不凭摘要、旧代码或 Python 经验猜测。目录不可用时说明缺口，继续独立工作。

新项目优先用原生 API、标准库和[功能模板](references/rpa-practices/references/feature-templates/README.md)，不用「增强工具2026」。旧项目不强制迁移。禁止复制、重写市场指令源码或修改安装副本 `xbot_extensions`。

## 验证与同步

只对新增或修改的 Python 文件做语法检查。纯注释改动可跳过，字符串改动仍需检查。库存、重试、状态流转、订单关联或打款等逻辑仅在计算结果或业务判断发生变化时用针对性样本验证。网页只核实新增、变动或缺乏依据的步骤。默认不新增测试文件或做无关全量检查。高风险写入前说明影响，业务规则变更同步 PRD。

普通任务简短说明结果，有影响结论的验证缺口再补充。静态检查、模拟、网页探测和发布成功都不能代替影刀实机验收。

**部署完成判定**　开发机脚本返回 `status=success` 即部署完成。影刀负责订阅同步，仅部署不登录运行机、不等下轮。部署及复查不例行核对运行机版本、文件或源码，明确出现同步异常才查应用包。

## 按需查阅

- [网页流程](references/rpa-practices/references/web.md)按改动选节。缺定位依据时不猜 XPath。用户要求[探测](references/web-workflow-extraction/guide.md)默认含编码和静态验收，明确只读或不修改时除外。表格搬运查 [WPS](references/spreadsheet-operations/guide.md)。
- 按需查[日志规则](references/rpa-practices/references/logging.md)、[钉钉](references/rpa-practices/references/dingtalk.md)、[市场指令](references/code-quality/references/coding-style.md#市场指令与依赖)、[凭据与运行参数](references/code-quality/references/coding-style.md#配置变更的核对与验收)或[其他实践](references/rpa-practices/guide.md)。只改日志文案无需另读专题。
- 单独 Push 不部署。[部署](references/xbot-tools/guide.md#应用开发闭环)和[运行机补跑](references/xbot-tools/references/file-trigger-run.md)直接用对应脚本。直接操作 [Studio 或 CLI](references/xbot-tools/guide.md#studio-与-cli-操作)才查操作说明，直接用 CLI 另读同级 `shadowbot-cli`。
- 授权且可安全补跑时立即执行，不等定时。触发失败或不明[停止触发](references/xbot-tools/guide.md#run-and-inspect-tasks)，不绕行。正式验收查运行机[同轮业务结果](references/rpa-practices/references/troubleshooting.md#修复与单轮验收)，专项查日志按[标准报告](references/rpa-practices/references/incident-log-investigation.md)。
