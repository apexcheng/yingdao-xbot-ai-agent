---
name: shadowbot-development
description: Windows 影刀 xbot／编码版 RPA 的定位、新建、开发、网页探测、WPS、审查、日志诊断和部署。Studio、xbot-bash、重载与发布见 references/xbot-tools/guide.md。普通 Python、网页和工作簿任务无需加载。
---

# Windows 影刀 xbot 开发

## 开始任务

在当前工作区定位真实影刀项目。共享知识库位于 `~/.agents/skills/shadowbot-development/`，下方链接相对本目录，业务文件相对目标项目。

- 简单改动只需本入口和目标代码，必要时沿直接调用查证。复用已确认的路径、定位依据和未变的规则。业务细节只查相关 PRD，技术问题直达所需章节，不因文中有链接就逐层通读。知识目录不可用时说明缺口，继续独立工作。缺少依据才查[同类案例](reference-projects/README.md)。
- 普通开发不例行执行 `git status` 或 `git diff`。审查差异、指定提交或处理冲突时按需使用 Git。

## 项目分析与执行边界

- 开发机负责开发、调试、网页探测和定位验证，不试跑正式任务。正式任务在运行机验收，查该轮日志和实际业务结果。
- WPS、`xbot.*` 和市场指令约束影刀运行时代码。开发期检查不要求本机 Python 能导入 xbot，也无需为读表启动 WPS。开发期网页探测在 Windows DevSpace 用 `browser-control`，本机 Codex 用原生浏览器，其他环境按相应浏览器规则。
- 开发、操作 Studio、部署、运行分别按本次或仍有效的长期授权执行。只读或暂不运行时不触发。单独 Push 不部署，部署授权不含运行或编辑 Visual Flow。未经明确要求不启动影刀主程序。可视化编辑和安装依赖由用户处理。

## 代码实现

- `run.py` 保留 Code 流入口 `main(args)`，按业务顺序自上而下执行，导入统一放在模块顶层。
- 数据获取层返回真实结果并传播技术异常。空值、重复、停止、跳过或继续由业务规则决定。按业务和 API 契约保留必要保护，不为假设增加抽象、预检、重试或兜底。
- 变量、常量和配置随相关逻辑处理，不单独安排编码前阅读或交付前复查。实现有疑问时查[编码标准](references/code-quality/references/coding-style.md)，对比、精简或审查时参考[代码质量指南](references/code-quality/guide.md)。
- 业务代码只用已有元素库名称，严禁创建、改写或格式化 `selectorsV2.xml`，需要调整由用户通过影刀编辑器完成。

## xbot 与知识库

不确定 xbot 或市场指令用法时，先用[知识导航](llms.txt)或[根目录 QMD](README.md#查找知识与使用工具)查正式正文。已有可靠依据就复用，库中缺失才查源码，不凭摘要、旧代码或 Python 经验猜 API。

新项目优先用影刀原生 API、Python 标准库和[功能模板](references/rpa-practices/references/feature-templates/README.md)，不安装或调用「增强工具2026」。旧项目不强制迁移。禁止复制、重写市场指令源码或修改安装副本 `xbot_extensions` 的代码、资源与元数据。

## 验证与同步

普通开发只对新增或修改的 Python 文件做语法检查。提示、日志文字或固定等待时长小改无需模拟。库存计算、重试、状态流转、订单关联或打款逻辑用针对性样本验证。网页仅核实新增、变动或缺少依据的步骤。默认不新增测试文件或做无关全量检查。高风险写入前说明影响，业务规则变更同步项目 PRD。

**部署完成判定**　开发机脚本返回 `status=success` 即完成。影刀负责订阅同步。只要求部署时不登录运行机，不等下轮。部署和复查均不例行核对运行机版本、文件或源码，仅明确出现同步异常时排查应用包。

## 按需查阅

- 编写网页流程查[取数、环境、加载与标签页](references/rpa-practices/references/web.md)，缺少定位依据时查[网页探测](references/web-workflow-extraction/guide.md)，不猜 XPath。
- Excel、CSV 和 RAW 搬运查[表格操作](references/spreadsheet-operations/guide.md)。修改[业务日志](references/rpa-practices/references/logging.md)或[钉钉通知](references/rpa-practices/references/dingtalk.md)时只读相应章节。
- 使用扩展查[市场指令与依赖](references/code-quality/references/coding-style.md#市场指令与依赖)。修改或审查账号、密码、Token 或运行参数时查[配置与凭据](references/code-quality/references/coding-style.md#配置变更的核对与验收)。新增根目录 `.py` 文件时避免[流程重名](references/xbot-tools/references/project-diagnostics.md#4-flow-重名导致的假损坏)。
- [Studio 与 CLI](references/xbot-tools/guide.md#studio-与-cli-操作)按操作查阅，CLI 查询和执行另读同级 `shadowbot-cli`。发布按[部署与 Git](references/xbot-tools/guide.md#应用开发闭环)执行。
- **运行机补跑**　已授权且可安全重跑时不等定时。地址已知时不另验机或预查忙闲，直接按应用全名调用[文件触发](references/xbot-tools/references/file-trigger-run.md)。[CLI 触发失败](references/xbot-tools/guide.md#run-and-inspect-tasks)时停止触发，不绕行。
- **专项查影刀日志与标准报告**　查[日志与录屏](references/rpa-practices/references/incident-log-investigation.md)。修复故障时按[单轮业务结果验收](references/rpa-practices/references/troubleshooting.md#修复与单轮验收)。跨轮状态、导出与组合流程查[实践索引](references/rpa-practices/guide.md)。
