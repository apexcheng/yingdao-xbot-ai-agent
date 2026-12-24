# 影刀浏览器操作方法整理

> 保留的 Python 片段依赖当前流程已取得的 `browser`、`page` 或 `element`，定位值和页面状态由项目确认。片段不是独立脚本；[示例边界](../AGENTS.md)。

> 定位：影刀 / xbot 操作浏览器的开发者参数手册。
> 重点：把 `xbot.web` 常用方法、参数、默认值、可选值写清楚。
> 规则：字符串参数必须按文档中的值原样传入，例如 `mode="chrome"`。

网页实现路线及 HTTP 例外见[网页实践](../../references/rpa-practices/references/web.md)。

---

## 0. 相关基础文档

| 文档 | 说明 |
|---|---|
| [`package.md`](package.md) | 元素库、图像库、资源文件、全局变量 |
| [`notification.md`](notification.md) | 桌面通知和对话框 |
| [`logging.md`](logging.md) | 日志记录 |
| [`win32.md`](win32.md) | Windows 桌面自动化 |

---

## 1. 核验来源

本页按本机可见 ShadowBot 6.3.13 内置 `xbot/web/__init__.py`、`browser.py` 和 `element.py` 核对；与 6.3.12 对应源码哈希一致。安装目录随版本变化；其他版本用 `inspect.getfile(xbot.web)` 定位当前实现，不复制固定绝对路径。

---

## 2. 元素库与 XPath / CSS

项目已有元素库名称时，可直接使用 `browser.find("元素名")`。已有用户确认或实测的 XPath / CSS 时直接复用；没有可靠定位时，只能依据当前真实 DOM 提取，不得凭印象猜测标签、属性、层级或自行转换选择器。无法获得真实定位时应停止该定位步骤并索取依据；具体探测与阻塞处理见 [网页操作流程与 XPath 探测](../../references/web-workflow-extraction/guide.md)。

```python
element = browser.find("搜索框", timeout=10)
element = browser.find_by_xpath('//div[@class="item"]', timeout=10)
element = browser.find_by_css('.item', timeout=10)
```

---

## 3. 原生与可视化能力分工

| 层级 | 推荐使用场景 | 返回对象 |
|---|---|---|
| `xbot.web` | 普通网页自动化主线 | 原生 `WebBrowser` / `WebElement` |
| `xbot_visual.web` | 影刀可视化组件内部 | 多数为原生对象 |

单次等待唯一元素出现使用原生 `find_by_xpath(..., timeout=...)`。按 [等待元素](#11-等待元素) 处理循环判断，按 [上传和下载](#21-上传和下载) 核对下载完成参数。

需要跨 iframe XPath 定位时，项目安装对应市场指令后按 [`iframe2 / XPath跨域获取网页元素`](iframe2-extension.md) 的公开接口调用。

---

## 4. 浏览器类型 `mode`

| 浏览器 | 正确写法 | 说明 |
|---|---|---|
| 自动选择 | `mode="auto"` | 自动选择浏览器类型 |
| 影刀内置浏览器 | `mode="cef"` | 影刀内置浏览器 |
| 谷歌浏览器 | `mode="chrome"` | Google Chrome |
| Edge 浏览器 | `mode="edge"` | Microsoft Edge |
| IE 浏览器 | `mode="ie"` | Internet Explorer |
| 360 安全浏览器 | `mode="360se"` | 360 安全浏览器 |
| 火狐浏览器 | `mode="firefox"` | Firefox |

---

## 5. 打开网页：`xbot.web.create()`

```text
非执行调用说明（不可直接运行）：

from xbot import web

browser = web.create(
    url="https://example.com",
    mode="chrome",
    load_timeout=20,
    stop_if_timeout=False,
    silent_running=False,
    executable_path=None,
    arguments=None,
)
```

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---:|---|---|
| `url` | `str` | 是 | 无 | 要打开的网页地址 |
| `mode` | `str` | 否 | `"cef"` | 浏览器类型，必须小写 |
| `load_timeout` | `int` / `float` | 否 | `20` | `0` 不等待；`-1` 无限等待 |
| `stop_if_timeout` | `bool` | 否 | `False` | 页面加载超时后是否停止加载 |
| `silent_running` | `bool` | 否 | `False` | 是否静默运行 |
| `executable_path` | `str` / `None` | 否 | `None` | 自定义浏览器路径 |
| `arguments` | `list` / `str` / `None` | 否 | `None` | 启动参数 |

---

## 6. 获取网页：`get()` / `get_active()` / `get_all()`

```python
browser = web.get(title="订单")
browser = web.get_active(mode="chrome")
browsers = web.get_all(mode="chrome")
```

注意：`web.get_active()` 依赖浏览器已经启动；如果当前还没有启动浏览器，这里会获取失败。`web.get_all()` 在指定用户环境没有浏览器窗口（包括浏览器进程未启动）时也会抛异常，而不是返回空列表。普通业务需要打开目标 Page 时直接使用 `web.create(url=..., mode=...)`，无需先调用 `get_all()`。

只有确实需要枚举已有 Page（如批量清理或接管网页新开的标签页）时才使用 `web.get_all()`。批量清理时可将“未找到指定用户环境的浏览器窗口”视为没有待清理页面，其它异常仍应抛出。

多 Chrome Profile 场景要特别注意：`web.get_all(mode="chrome")` 受当前用户环境影响。要获取或关闭某个 Profile 下的页面，必须先用 `web.set_user_environment(...)` 切换到该 Profile，再调用 `web.get_all(...)`；不要在一个 Profile 环境下直接假设能拿到其它 Profile 的页面。

长期运行的多 Profile 自动化通常还需要在收尾时清理残留页面。清理某个 Profile 前同样先切换用户环境；日常目标如果只是防止页面越积越多，应保留该 Profile 的最后一个页面，避免把对应 Chrome 实例一起完全关闭，影响后续复用登录状态：

下例适用于对应 Profile 的全部页面已由当前流程接管，且无待保留的故障页的情况。Profile 中混有用户工作页时，不能直接按 `get_all()[:-1]` 清理，应只关闭当前流程已确认接管的页面。

```text
非执行调用说明（不可直接运行）：

for profile in dict.fromkeys(profiles):
    profile = str(profile or "Default").strip() or "Default"
    web.set_user_environment(mode="chrome", profile_name=profile, specifield_userdata=False, user_data_dir=None)
    try:
        pages = web.get_all(mode="chrome")
    except Exception as e:
        if "未找到指定用户环境的浏览器窗口" in str(e):
            pages = []
        else:
            raise
    for page in pages[:-1]:
        page.close()
```

这里的 `[:-1]` 是有意保留最后一个页面，不是遗漏。只有业务明确要求完全退出浏览器时，才关闭全部页面或使用 `web.close_all()`。页面清理还要遵守所有权边界：只清理由当前自动化流程接管的页面，不要因为 `get_all()` 能获取到就关闭用户手工保留的工作页。

复用 Profile 登录态时，优先先检查当前目标站点是否已经登录，再决定是否进入登录流程；登录态判断必须以该站点真实页面、URL、元素或已验证 Cookie 规则为准，不要把一个站点的判断方式泛化到其它平台。

| 方法 | 主要参数 | 说明 |
|---|---|---|
| `get(title=None, url=None, mode='cef', ...)` | `title` / `url` / `mode` / `open_page` / `page_url` | 按标题或网址匹配已打开网页；找不到匹配页面时直接抛异常，不会返回 `None`（2026-09-30 运行验证） |
| `get_active(mode='cef', ...)` | `mode` | 获取当前激活网页 |
| `get_all(mode='cef', ...)` | `title` / `url` / `use_wildcard` | 获取所有网页 |

---

## 7. 关闭网页：`close()` / `close_all()`

```text
非执行调用说明（不可直接运行）：

browser.close(ignore_beforeunload=False)
web.close_all(mode="chrome", task_kill=False, ignore_beforeunload=False)
```

关闭范围遵循[Page 与下载操作](../../references/rpa-practices/references/web.md#page-与下载操作)的页面归属和 Profile 边界。

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `ignore_beforeunload` | `bool` | `False` | 是否忽略“确认离开页面”弹窗 |
| `mode` | `str` | `"cef"` | 要关闭的浏览器类型 |
| `task_kill` | `bool` | `False` | 是否强制结束浏览器进程 |

---

## 8. `Browser` 常用方法

`xbot.web.Browser` 是网页对象。

| 方法 | 作用 |
|---|---|
| `get_url()` | 获取当前网页地址 |
| `get_title()` | 获取当前网页标题 |
| `get_text()` | 获取页面文本 |
| `get_html()` | 获取页面 HTML |
| `activate()` | 激活网页 |
| `activateTab()` | 激活标签页 |
| `close(ignore_beforeunload=False)` | 关闭当前网页 |
| `navigate(url, load_timeout=20)` | 跳转网址 |
| `go_back(load_timeout=20)` | 后退 |
| `go_forward(load_timeout=20)` | 前进 |
| `reload(ignore_cache=False, load_timeout=20)` | 刷新页面 |
| `stop_load()` | 停止加载 |
| `wait_load_completed(timeout=20)` | 等待页面加载完成 |
| `find(selector, timeout=20)` | 查找单个元素 |
| `find_all(selector, timeout=20)` | 查找多个元素 |
| `find_by_css(css_selector, timeout=20)` | 按 CSS 查找单个元素 |
| `find_all_by_css(css_selector, timeout=20)` | 按 CSS 查找多个元素 |
| `find_by_xpath(xpath_selector, timeout=20)` | 按 XPath 查找单个元素 |
| `find_all_by_xpath(xpath_selector, timeout=20)` | 按 XPath 查找多个元素 |
| `scroll_to(location, ...)` | 滚动页面 |
| `execute_javascript(code, argument=None, execution_world="ISOLATED")` | 执行 JavaScript |
| `handle_javascript_dialog(dialog_result, text=None, wait_appear_timeout=20)` | 处理 JS 弹窗 |
| `get_javascript_dialog_text(wait_appear_timeout=20)` | 获取 JS 弹窗文本 |
| `start_monitor_network(...)` | 开始网络监听 |
| `get_responses(...)` | 获取已监听响应 |
| `stop_monitor_network()` | 停止网络监听 |
| `http_request(...)` | 发起网页 HTTP 请求 |
| `screenshot(...)` | 截图 |

---

## 9. 页面基础信息和加载控制

```text
非执行调用说明（不可直接运行）：

url = browser.get_url()
title = browser.get_title()
text = browser.get_text()
html = browser.get_html()

browser.activate()
browser.activateTab()
browser.navigate("https://example.com/list", load_timeout=20)
browser.go_back(load_timeout=20)
browser.go_forward(load_timeout=20)
browser.reload(ignore_cache=False, load_timeout=20)
browser.stop_load()
browser.wait_load_completed(timeout=20)
```

### Page 加载后的统一等待

`wait_load_completed()` 只等待 Page 加载完成，不包含额外的 JS 初始化等待。新建、跳转、刷新后的等待约定见[Page 与下载操作](../../references/rpa-practices/references/web.md#page-与下载操作)。

页面加载完成不代表异步业务数据、按钮或导出任务已就绪；仍需根据实际业务状态等待，不对每次普通点击无条件叠加固定等待。

| 方法 | 参数 | 说明 |
|---|---|---|
| `navigate(url, load_timeout=20)` | `url: str` | 跳转网址 |
| `go_back(load_timeout=20)` | `load_timeout` | 后退 |
| `go_forward(load_timeout=20)` | `load_timeout` | 前进 |
| `reload(ignore_cache=False, load_timeout=20)` | `ignore_cache: bool` | 是否忽略缓存刷新 |
| `wait_load_completed(timeout=20)` | `timeout` | `-1` 无限等待，正数为秒 |

---

## 10. 查找元素

```python
element = browser.find("按钮_查询", timeout=10)
elements = browser.find_all("商品列表项", timeout=10)
element = browser.find_by_css("#kw", timeout=10)
elements = browser.find_all_by_css(".item", timeout=10)
element = browser.find_by_xpath('//input[@name="q"]', timeout=10)
elements = browser.find_all_by_xpath('//div[@class="item"]', timeout=10)
```

从已找到的元素内部继续查找时，直接对元素调用同名方法，并使用以 `.//` 开头的相对 XPath：

```python
row = browser.find_by_xpath('//div[@role="row"]', timeout=10)
name_element = row.find_by_xpath('.//div[@aria-colindex="2"]', timeout=2)
buttons = row.find_all_by_xpath('.//button[contains(@class, "action")]', timeout=2)
```

注意：元素内部查找必须使用 `.//` 表示“从当前元素向下查找”。写成 `//` 会从整个页面根节点开始查找，可能匹配到其他行中的元素。

定位规则应以当前真实 DOM 为准。优先选择稳定文本、稳定属性、父子关系、元素语义或项目已有元素库；不要只依赖明显随机生成的 class，也不要因为按钮文案相同就假设 DOM 结构相同。已有 XPath / CSS 失效时，优先重新确认页面结构并修正定位规则，不要在业务代码里堆多个未经验证的候选 XPath 作为兜底，否则容易在页面变化后静默点错元素。

| 方法 | 参数 | 类型 |
|---|---|---|
| `find` | `selector` | `str`（元素库名称） |
| `find_all` | `selector` | `str`（元素库名称） |
| `find_by_css` | `css_selector` | `str` |
| `find_all_by_css` | `css_selector` | `str` |
| `find_by_xpath` | `xpath_selector` | `str` |
| `find_all_by_xpath` | `xpath_selector` | `str` |
| 所有查找方法 | `timeout` | `int` / `float` |

参数允许小数，实际等待见 [Win / Web 元素查找的超时下限](win32.md#元素查找的超时下限)。

| 方法 | 未找到 | 匹配多个 |
|---|---|---|
| `find()` | 抛异常 | 抛异常 |
| `find_all()` | 返回空列表 | 返回列表 |
| `find_by_css()` | 抛异常 | 抛异常 |
| `find_all_by_css()` | 返回空列表 | 返回列表 |
| `find_by_xpath()` | 抛异常 | 抛异常 |
| `find_all_by_xpath()` | 返回空列表 | 返回列表 |

当业务只是判断 XPath 元素是否存在、不存在或等待状态变化时，优先使用 `find_all_by_xpath(..., timeout=...)` 根据返回列表判断。不要通过捕获 `find_by_xpath()` 异常来表达“元素不存在”，因为 `find_by_xpath()` 在未找到和匹配多个元素时都会抛异常，容易把定位到多个元素等问题误判为“不存在”。

---

## 11. 等待元素

```python
element = browser.find_by_xpath('//button[contains(., "查询")]', timeout=10)
```

`find_by_xpath()` 自带超时等待，适合一次性等待并获取单个元素。需要循环刷新或判断页面状态时，在业务循环中用 `find_all_by_xpath(..., timeout=1)` 短时查找，按返回列表判断，并用业务设定的总超时退出。

---

## 12. `Element` 常用方法

`xbot.web.Element` 用于处理网页元素。

| 方法 | 作用 |
|---|---|
| `click()` | 点击元素 |
| `dblclick()` | 双击元素 |
| `hover()` | 鼠标悬停 |
| `focus()` | 聚焦元素 |
| `input(text)` | 输入文本 |
| `clipboard_input(text)` | 剪切板输入文本 |
| `get_text()` | 获取元素文本 |
| `get_html()` | 获取元素 HTML |
| `get_value()` | 获取元素值 |
| `set_value(value)` | 设置元素值 |
| `get_attribute(name)` | 获取元素属性 |
| `get_all_attributes()` | 获取全部属性 |
| `set_attribute(name, value)` | 设置属性 |
| `parent()` | 获取父元素 |
| `children()` | 获取子元素列表 |
| `check(mode)` | 复选框选中 / 取消 |
| `select(item, mode)` | 下拉框选择 |
| `select_by_index(index)` | 按下标选择 |
| `select_multiple(items, mode, append=False)` | 多选下拉选择 |
| `select_multiple_by_index(indexes, append=False)` | 按下标多选 |
| `is_displayed()` | 判断是否显示 |
| `is_enabled()` | 判断是否可用 |
| `is_checked()` | 判断是否选中 |
| `get_bounding(to96dpi=True, relative_to="screen")` | 获取元素矩形 |
| `scroll_to(location, behavior="instant", search_up=False)` | 滚动元素 |
| `execute_javascript(code, argument=None, execution_world="ISOLATED")` | 执行 JavaScript |
| `upload(file_path)` | 上传文件 |
| `download(file_folder, ...)` | 下载文件 |
| `drag_to(...)` | 拖拽元素 |
| `drag_to_by_cdp(...)` | 用 CDP 拖拽 |

---

## 13. 点击、双击、悬停、聚焦

```text
非执行调用说明（不可直接运行）：

element.click(button="left", simulative=True, keys="none", delay_after=0.3)
element.dblclick(simulative=True, delay_after=0.3)
element.hover(simulative=True, delay_after=0.3)
element.hover(simulative=True, delay_after=0.3, anchor=("middleCenter", -100, 0))
element.focus()
```

### 13.1 `click()` 参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `button` | `str` | `"left"` | 鼠标左键 / 右键，必须小写 |
| `simulative` | `bool` | `True` | 是否模拟人工点击 |
| `keys` | `str` | `"none"` | 辅助键，必须小写 |
| `delay_after` | `int` / `float` | `1` | 操作后等待 |
| `move_mouse` | `bool` | `False` | 是否显示鼠标轨迹 |
| `anchor` | `tuple` / `None` | `None` | 点击位置和偏移 |

### 13.2 `anchor` 可选值

`anchor` 参数结构为 `(sudoku_part, offset_x, offset_y)`：

- `sudoku_part`：元素内的锚点位置。
- `offset_x`：相对锚点的水平偏移量，负数向左，正数向右。
- `offset_y`：相对锚点的垂直偏移量，负数向上，正数向下。

| 第一项 | 说明 |
|---|---|
| `"topLeft"` | 左上 |
| `"topCenter"` | 上中 |
| `"topRight"` | 右上 |
| `"middleLeft"` | 左中 |
| `"middleCenter"` | 中心 |
| `"middleRight"` | 右中 |
| `"bottomLeft"` | 左下 |
| `"bottomCenter"` | 下中 |
| `"bottomRight"` | 右下 |
| `"random"` | 随机位置 |

### 13.3 `hover()` 参数

```text
非执行调用说明（不可直接运行）：

element.hover(simulative=True, delay_after=1, anchor=None)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `simulative` | `bool` | `True` | 是否模拟人工移动（鼠标轨迹） |
| `delay_after` | `int` / `float` | `1` | 操作后等待 |
| `anchor` | `tuple` / `None` | `None` | 悬停位置和偏移，结构为 `(sudoku_part, offset_x, offset_y)`；为 `None` 时悬停在元素中心且无偏移 |

示例：悬停在元素中心左侧 100px：

```text
非执行调用说明（不可直接运行）：

element.hover(anchor=("middleCenter", -100, 0))
```

---

## 14. 输入文本

### 14.1 普通输入

```text
非执行调用说明（不可直接运行）：

element.input(
    text="测试内容",
    simulative=True,
    cdp_input=False,
    driver_input=False,
    append=False,
    contains_hotkey=False,
    force_ime_ENG=False,
    send_key_delay=50,
    focus_timeout=1000,
    delay_after=0.3,
    click_before_input=True,
    input_check=False,
    retry_times=3,
    check_value="",
)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | 必填 | 要输入的内容 |
| `simulative` | `bool` | `True` | 是否模拟人工输入 |
| `cdp_input` | `bool` | `False` | 极速直写输入 |
| `driver_input` | `bool` | `False` | 驱动输入，非静默模式下生效 |
| `append` | `bool` | `False` | 是否追加输入 |
| `contains_hotkey` | `bool` | `False` | 输入内容是否包含快捷键 |
| `force_ime_ENG` | `bool` | `False` | 是否强制英文输入法 |
| `send_key_delay` | `int` | `50` | 按键间隔（毫秒） |
| `focus_timeout` | `int` | `1000` | 获取焦点超时（毫秒） |
| `delay_after` | `int` / `float` | `1` | 操作后等待 |
| `click_before_input` | `bool` | `True` | 输入前是否点击元素 |
| `input_check` | `bool` | `False` | 是否开启输入校验 |
| `retry_times` | `int` | `3` | 校验失败重试次数 |
| `check_value` | `str` | `""` | 校验目标值 |

### 14.2 剪切板输入

```text
非执行调用说明（不可直接运行）：

element.clipboard_input(
    "中文内容",
    append=False,
    focus_timeout=1000,
    delay_after=0.3,
    send_key_delay=50,
    click_before_input=True,
)
```

推荐：中文、长文本、输入法不稳定时，优先用 `clipboard_input()`。

---

## 15. 文本、源码、属性和值

```text
非执行调用说明（不可直接运行）：

text = element.get_text()
html = element.get_html()
value = element.get_value()
element.set_value("新值")
href = element.get_attribute("href")
url = element.get_attribute("absoluteUrl")
attrs = element.get_all_attributes()
element.set_attribute("data-id", "123")
```

| 方法 | 参数 | 说明 |
|---|---|---|
| `get_text()` | 无 | 获取元素文本 |
| `get_html()` | 无 | 获取元素 HTML |
| `get_value()` | 无 | 获取元素值 |
| `set_value(value)` | `value: str` | 设置元素值 |
| `get_attribute(name)` | `name: str` | 获取属性；`"absoluteUrl"` 可取绝对链接 |
| `get_all_attributes()` | 无 | 获取全部属性 |
| `set_attribute(name, value)` | `str, str` | 设置属性 |

### 15.1 `get_text()` 暂时读取不到动态渲染文本

动态页面中，元素已经可以定位时，`get_text()` 仍可能拿不到完整业务文本。先区分文字更新与界面替换元素，见[读取已有元素的文本](win32.md#77-读取已有元素的文本)。

另有一类不同故障：SPA / React 刷新后，已定位的旧元素在读取 `get_text()` 或点击时出现 Code 106（元素 ID 失效）。此时重新定位当前 DOM，必要时一次性通过 `page.execute_javascript()` 读取当前行数据，不要反复操作旧的 `row`、`td` 对象。先检查实际页面、遮挡和登录状态；不要把 Code 106 与文本尚未渲染混为一谈。异步导出任务处理见 [网页自动化实践](../../references/rpa-practices/references/web.md)。

1. 若已确认文字会在同一个节点上更新，先定位一次，再在总超时内轮询读取同一个对象。已经确认界面替换了节点时，按状态变化重新定位。
2. 页面视觉上已经显示值，但 `get_text()` / `get_html()` 始终缺少动态渲染内容：不要继续重复 `get_text()`；改从真实 DOM 的 `textContent` 读取，再按业务格式判断。

```python
import re
import time

element = page.find_by_xpath(value_xpath, timeout=1)
deadline = time.monotonic() + 3

while True:
    text = element.get_text()

    if re.fullmatch(r"\d+", text.strip()):
        break

    if time.monotonic() >= deadline:
        raise RuntimeError(f"动态文本加载超时：{text}")

    time.sleep(0.2)
```

正则应替换为当前业务值最终应满足的格式。

如果页面已经能看到动态数字，但 `get_text()` / `get_html()` 仍持续缺失这些值，可直接对当前元素读取 DOM `textContent`：

```python
element = page.find_by_xpath(countdown_xpath, timeout=1)
text = element.execute_javascript(
    """
    function (element, args) {
        return element.textContent;
    }
    """
)
```

真实案例中，倒计时视觉显示 `06 分 08 秒 后结束`，但 `get_text()` 只能得到 `分 秒 后结束`；此时继续轮询 `get_text()` 不会补出数字，应改读 `textContent` 后再用正则解析。动态内容本身仍可能延迟出现，因此 `textContent` 也应按“短间隔轮询 + 总超时”控制，不要无限等待。

---

## 16. 复选框和下拉框

```text
非执行调用说明（不可直接运行）：

element.check("check")
element.check("uncheck")
element.check("toggle")
checked = element.is_checked()

element.select("选项文本", mode="fuzzy")
element.select_by_index(0)
element.select_multiple(["选项1", "选项2"], mode="fuzzy", append=False)
element.select_multiple_by_index([0, 2], append=False)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `mode` | `str` | `"fuzzy"` | 下拉框匹配模式 |
| `append` | `bool` | `False` | 是否追加选择 |
| `item` | `str` | 必填 | 单选文本 |
| `items` | `list[str]` | 必填 | 多选文本 |
| `index` | `int` | 必填 | 单选下标 |
| `indexes` | `list[int]` | 必填 | 多选下标 |

---

## 17. 状态、坐标、滚动

```python
visible = element.is_displayed()
enabled = element.is_enabled()
checked = element.is_checked()
x, y, width, height = element.get_bounding(to96dpi=True, relative_to="screen")
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `to96dpi` | `bool` | `True` | 是否转换为 96 DPI |
| `relative_to` | `str` | `"screen"` | 相对屏幕或窗口客户区 |

```text
非执行调用说明（不可直接运行）：

browser.scroll_to(location="bottom", behavior="smooth")
browser.scroll_to(location="point", top=500, left=0)
element.scroll_to(location="bottom", behavior="instant", search_up=True)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `location` | `str` | `"bottom"` | `"bottom"` / `"top"` / `"point"` / `"oneScreen"` |
| `behavior` | `str` | `"instant"` / 页面常见 `"smooth"` | 滚动效果 |
| `top` | `int` | `0` | 指定纵坐标 |
| `left` | `int` | `0` | 指定横坐标 |
| `search_up` | `bool` | `False` | 无滚动条时是否向上找可滚动父级 |

处理懒加载、无限滚动或内部滚动容器时，不能只执行滚动动作。至少要确认实际滚动对象是整页还是内部容器，并在每轮滚动后检查数据量是否增长、是否出现“查看更多”入口、是否已经到底以及结果是否需要去重。连续滚动后数据量不再变化时，应按当前业务规则结束或报错，不要无限滚动。

---

## 18. 执行 JavaScript

```python
result = browser.execute_javascript(
    """
    function (element, args) {
        return document.title;
    }
    """,
    argument=None,
    execution_world="ISOLATED",
)

result = element.execute_javascript(
    """
    function (element, args) {
        return element.innerText;
    }
    """,
    argument=None,
    execution_world="ISOLATED",
)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `code` | `str` | 必填 | JS 函数字符串，必须是函数形式 |
| `argument` | `str` / `None` | `None` | 传给 JS 的参数，复杂对象建议转 JSON 字符串 |
| `execution_world` | `str` | `"ISOLATED"` | `"ISOLATED"` / `"MAIN"` |

注意：

- `execution_world` 建议按文档中的大写值传入，不要自行改成小写
- 需要隔离执行时优先用 `"ISOLATED"`
- 需要直接访问页面主环境对象时再考虑 `"MAIN"`

---

## 19. 网页弹窗

```text
非执行调用说明（不可直接运行）：

browser.handle_javascript_dialog("ok", text=None, wait_appear_timeout=20)
browser.handle_javascript_dialog("cancel", wait_appear_timeout=20)
text = browser.get_javascript_dialog_text(wait_appear_timeout=20)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `dialog_result` | `str` | `"ok"` | `"ok"` / `"cancel"` |
| `text` | `str` / `None` | `None` | prompt 输入内容 |
| `wait_appear_timeout` | `int` / `float` | `20` | 等待弹窗出现 |

---

## 20. Cookie

```text
非执行调用说明（不可直接运行）：

cookies = web.get_cookies("https://example.com", mode="chrome")
cookie = web.get_cookie("https://example.com", mode="chrome", name="token")
web.set_cookie("https://example.com", mode="chrome", name="token", value="abc")
web.remove_cookie("https://example.com", "token", mode="chrome")
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | 必填 | Cookie 对应网址 |
| `mode` | `str` | `"cef"` | 浏览器类型 |
| `name` | `str` / `None` | `None` | Cookie 名称 |
| `value` | `str` / `None` | `None` | Cookie 值 |
| `domain` | `str` / `None` | `None` | 域名 |
| `path` | `str` / `None` | `None` | 路径 |
| `secure` | `bool` / `None` | `None` | 是否 secure |
| `session` | `bool` / `None` | `None` | 是否会话 Cookie |
| `sessionCookie` | `bool` | `True` | `set_cookie` 中是否为会话 Cookie |
| `expires` | `int` | `100` | 持久化 Cookie 有效秒数 |
| `httpOnly` | `bool` | `False` | 是否 HttpOnly |

---

## 21. 上传和下载

```text
非执行调用说明（不可直接运行）：

web.handle_upload_dialog(
    filenames=[r"C:\test.txt"],
    dialog_result="ok",
    mode="chrome",
    simulative=False,
    clipboard_input=True,
    wait_appear_timeout=20,
)

file_path = web.handle_save_dialog(
    file_folder=r"C:\Downloads",
    dialog_result="ok",
    mode="chrome",
    file_name="demo.xlsx",
    overwrite=True,
    wait_complete=True,
    wait_complete_timeout=300,
)

element.upload(r"C:\test.txt")
file_path = element.download(r"C:\Downloads", file_name="result.xlsx", wait_complete=True)
file_path = browser.dowload_url(
    "https://example.com/demo.xlsx",
    r"C:\Downloads",
    file_name="demo.xlsx",
    overwrite=True,
    wait_complete=True,
)
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `filenames` | `str` / `list[str]` | 必填 | 单文件或多文件 |
| `dialog_result` | `str` | `"ok"` | `"ok"` / `"cancel"` |
| `file_folder` | `str` | 必填 | 保存目录 |
| `file_name` | `str` / `None` | `None` | 保存文件名 |
| `overwrite` | `bool` | `True` | 同名是否覆盖 |

以下默认值按影刀 6.4.14 的内置接口声明核对，未做下载运行验证。`wait_complete`（`bool`）控制是否等待下载完成，`wait_complete_timeout`（`int` / `float`）为完成等待的秒数。

| 下载方法 | `wait_complete` | `wait_complete_timeout` |
|---|---|---|
| `web.handle_save_dialog()` | `False` | `300` |
| `WebElement.download()` | `True` | `300` |
| `Browser.dowload_url()` | `False` | `60` |

按下载地址下载的方法名为 `dowload_url`，调用时保留此拼写。

需要等待原生下载完成时，设置 `wait_complete` 和 `wait_complete_timeout`。如果点击触发的下载未直接返回可靠的本轮文件路径，按[下载等待模板](../../references/rpa-practices/references/feature-templates/download-wait.md)检查文件是否写完。

---

## 22. 截图

```text
非执行调用说明（不可直接运行）：

browser.screenshot(
    folder_path=r"C:\screenshots",
    file_name="page.png",
    full_size=True,
    piece_height=0,
    height=0,
)

path = element.screenshot(
    folder_path=r"C:\screenshots",
    filename="button.png",
)
```

| 参数 | 类型 | 默认值 |
|---|---|---|
| `folder_path` | `str` | 必填 |
| `file_name` / `filename` | `str` / `None` | `None` |
| `full_size` | `bool` | `True` |
| `piece_height` | `int` | `0` |
| `height` | `int` | `0` |

---

## 23. 网络监听和请求

```text
非执行调用说明（不可直接运行）：

# 开始监听必须放在触发页面请求之前；URL 不需要写完整，尽量用通配符提高命中率
browser.start_monitor_network(url="*client.action*", use_wildcard=True, resource_type="XHR|Fetch")

# 已在 start_monitor_network 里限定采集范围，直接读取当前监听结果
responses = browser.get_responses()
browser.stop_monitor_network()

result = browser.http_request(
    url="https://example.com/api/list",
    method="GET",
    headers={"token": "abc"},
    body=None,
    save_filename=None,
    connect_timeout=30,
    dowload_timeout=300,
)
```

`stop_monitor_network()` 和 `stop_load()` 的异常处理见[异常收尾](../../references/code-quality/references/coding-style.md#6-异常收尾与日志)。

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | `""` | 过滤请求 URL |
| `use_wildcard` | `bool` | `False` | 是否通配符匹配 |
| `resource_type` | `str` | `"All"` | `"All"` / `"XHR"` / `"Fetch"` / `"Script"` / `"Image"` 等 |
| `method` | `str` | `"GET"` | 请求方法 |
| `headers` | `dict` / `None` | `None` | 请求头 |
| `body` | 任意 / `None` | `None` | 请求体 |
| `save_filename` | `str` / `None` | `None` | 保存响应文件路径 |
| `connect_timeout` | `int` | `30` | 连接超时秒数 |
| `dowload_timeout` | `int` | `300` | 等待下载/响应超时秒数；源码拼写是 `dowload_timeout` |

`start_monitor_network()` / `get_responses()` 说明：

- 两个方法都支持 `url`、`use_wildcard`、`resource_type` 过滤；`resource_type` 可用 `|` 连接多个类型，例如 `"XHR|Fetch"`。
- 监听要在点击、刷新、滚动、加载更多等触发请求动作之前开启。
- 指定 URL 时优先使用通配符，例如 `url="*client.action*", use_wildcard=True`；不要强依赖完整 URL，避免查询参数或域名变化导致匹配不到。
- `start_monitor_network()` 用于确定本次采集范围。已经在开始监听时限定目标 URL 和资源类型时，后续直接调用 `get_responses()` 读取当前监听结果。
- 只有开始监听时有意保留较宽范围，并且读取阶段需要进一步划分结果时，才给 `get_responses()` 传入过滤参数。
- `get_responses()` 返回 `list[dict]`。单条记录常见键包括：`url`、`type`、`headers`、`body`、`base64Encoded`、`status`、`requestHeaders`、`requestBody`、`method`，读取方式如 `item["body"]`。
- `body` 的具体内容形态、非 JSON 响应和异常请求表现，仍建议以真实运行日志为准，需运行验证。

---

## 24. 拖拽

```text
非执行调用说明（不可直接运行）：

element.drag_to(top=100, left=0, simulative=True, move_speed="middle")
element.drag_to_by_cdp(targetX=500, targetY=300, targetType="viewport", move_speed="middle")
```

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `top` / `left` | `int` | `0` | 相对位移 |
| `targetX` / `targetY` | `int` | `0` | 目标坐标 |
| `targetType` | `str` | `"viewport"` | `"viewport"` / `"screen"` |
| `move_speed` | `str` | `"middle"` | `"instant"` / `"fast"` / `"middle"` / `"slow"` |

---

## 25. 自动处理弹窗和用户环境

```text
非执行调用说明（不可直接运行）：

web.auto_handle_popup(
    handle_method="close_dialog",
    close_button=close_button_selector,
)

web.auto_handle_popup(
    handle_method="execute_process",
    element_selector=target_selector,
    process="流程名",
    package=__name__,
)

web.set_user_environment(
    mode="chrome",
    profile_name="Profile 1",
    specifield_userdata=False,
    user_data_dir=None,
)
```

| 参数 | 可选值 | 说明 |
|---|---|---|
| `handle_method` | `"close_dialog"` / `"execute_process"` | 自动关闭弹窗 / 执行指定流程 |
| `close_button` | `Selector` | 关闭按钮选择器 |
| `element_selector` | `Selector` | 触发流程的目标元素 |
| `process` | `str` | 流程名，不要带 `.py` |
| `package` | `str` | 一般传 `__name__` |
| `mode` | `str` | 通常 `"chrome"` / `"edge"` |
| `profile_name` | `str` | 浏览器 Profile 名 |
| `specifield_userdata` | `bool` | 是否指定用户数据目录 |
| `user_data_dir` | `str` / `None` | `specifield_userdata=True` 时使用的用户数据目录 |

**Code 120（2026-12-08 真实影刀运行异常）：** 多个 Chrome 用户环境或插件同时启动时，未指定用户环境的 `web.create(mode="chrome", ...)` 也可能直接抛出 `xbot.errors.UIAError`，提示使用“激活浏览器用户/环境”指令指定目标用户环境。不能仅在 `get_all()` 或关闭页面前切换；按上面的调用形态，在首次创建或获取 Page 前指定已确认的目标 Profile。不要为了消除歧义关闭其他 Profile 或插件。当前证据确认了未指定时的失败，指定后的实机结果需以实际运行验收为准。

---

## 26. 排错速查

| 报错 / 现象 | 常见原因 | 处理 |
|---|---|---|
| 元素匹配多个 | 单元素查找要求唯一 | 改选择器，或用 `find_all*` 后自己取 |
| 中文输入异常 | 输入法干扰 | 改用 `clipboard_input()` |
| 下载后文件还没生成 | 没等下载完成 | 先使用原生下载等待参数。点击下载未返回可靠路径时，按本轮下载时间检查文件写完 |
