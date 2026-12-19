# 影刀开发经验与模板

Apply proven ShadowBot/Yingdao RPA practices for Web automation, Chinese business-context logs, DingTalk notifications, cross-run state, retries and troubleshooting. Project-level implementation examples belong to reference-projects; actual WPS rules are in spreadsheet-operations.

本专题汇总影刀实际开发经验，分技术专题与跨领域专项。**按任务需要读取对应参考文件**，不要求简单改动加载全部内容；API 签名仍查正式 xbot API 文档，常驻开发约束仍以全局影刀开发规则为准。

## 按场景读取

| 场景 | 必须按需阅读的材料 |
| --- | --- |
| 站点登录、下载完成等待、ntfy 收发、简单钉钉 Webhook、原生简写：新项目**不使用「增强工具2026」** | [功能模板直达索引](references/feature-templates/README.md)；只读当前所需的单篇模板 |
| Web 自动化：响应优先取数、后台异步导出任务绑定、SPA 动态元素失效 | [网页实践](references/web.md) |
| 中文业务上下文日志：输出格式、关键节点、异常记录与示例 | [日志实践](references/logging.md) |
| 用户明确要求调查某次影刀运行的日志或故障（不适用于晨检或日报） | [专项日志查证与现场交付](references/incident-log-investigation.md) |
| 登录验证码流程失败：核对同轮录屏、区分页面发送与短信接收 | [登录短信取证](references/incident-log-investigation.md#登录短信先证实页面接受发送再查短信接收) |
| 钉钉机器人业务通知：排版、分组、@ 规则及真实示例 | [钉钉通知实践](references/dingtalk.md) |
| 跨轮次状态示例、失败重试判断、业务结果与通知结果区分 | [跨轮次处理状态与重试](references/cross-run-state-and-retries.md) |
| 跨数据、网页、Excel / WPS、接口或环境的复杂故障，按实际证据分层排查 | [影刀编码版通用排错](references/troubleshooting.md) |

## 使用边界

- 表格更新的 Sheet 重试、RAW 清写异常和统一保存见 [spreadsheet-operations](../spreadsheet-operations/guide.md)。完整业务项目案例统一从知识库 `reference-projects/README.md` 按需检索。
- 钉钉通知的文案与排版从上述经验页读取；发送消息的函数、参数、返回值仍查 `xbot-api-docs/` 的对应正式事实页。
- 通用排错只在局部 API 排错不足以解决或故障跨层时使用，不把全部检查清单强加给普通小改。
