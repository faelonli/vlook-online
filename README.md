# VLOOK 在线版 · Typora 配置

本站托管定制的 VLOOK Hope 在线主题和排版增强插件，统一使用系统字体，使用 GitHub Pages 发布。

- 站点 https://faelonli.github.io/vlook-online/
- 官方项目 https://github.com/MadMaxChow/VLOOK
- 官方说明 https://madmaxchow.github.io/VLOOK/index.html#安装与使用
- 固定资源版本 `V2026.10.1`，上游提交 `5ba268d9682052712d9ed146d09fff9f3e2a64c6`

## 安装到 Typora

1. 使用 Typora 1.14 或更新版本。
2. 在偏好设置的 Markdown 中开启全部 Markdown 扩展语法和代码块选项。
3. 将 `typora-themes` 内的六个 CSS 文件复制到 Typora 主题目录并覆盖对应文件。三个主主题已内置全部样式，Typora 打开主题时直接读取本地文件。macOS 目录为 `~/Library/Application Support/abnerworks.Typora/themes`，也可在偏好设置 → 外观 → 打开主题目录中找到。
4. 在主题菜单选择 `Vlook Live Hope`。如刚复制的主题尚未出现，重启 Typora 后再选择。
5. 在偏好设置 → 导出中添加 HTML 模板，命名为 `VLOOK (live)`。
6. 将本仓库 `plugin-live.txt` 的完整内容复制到该模板的「在 <head /> 中添加」，开启导出主题样式。
7. 打开 Markdown 文档，选择文件 → 导出 → VLOOK (live)，然后在浏览器打开生成的 HTML。

## 日常使用

三个 Hope 主题默认关闭正文标题、目录和大纲的自动章节编号。手写的「2.5」「三、」等标题前缀会原样保留，有序列表仍按 Markdown 语法编号。

Hope 系列统一使用系统无衬线字体，macOS 使用系统字体及苹方，代码使用系统等宽字体。编辑区域及导出网页的阅读区域统一使用主题的默认纯色背景，随主题切换明暗配色，正文保留居中阅读宽度。侧栏随文档明暗配色显示中性灰色，当前文件使用柔和的灰色高亮。图片下方自动生成的 `CAPTION/题注 (...)` 编辑提示已隐藏，实际图注仍按原有语法显示。 `==高亮文字==` 使用黄色底色与深色文字，反引号包围的行内代码使用红色文字，深色模式下使用较亮的红色。行内公式与独立公式使用周围正文的字号，随 Typora 正文字号设置同步变化。公式字号修复同时包含在本地主题入口中，切换一次主题即可刷新已打开的文档。

外观调整源文件为 `customizations/hope.css`，已合入三个 Hope 在线主题及本地完整主题。`.user.css` 文件保留为轻量兼容文件，用于替换旧安装中的重复样式。更新在线主题后运行 `python3 scripts/sync-typora-themes.py` 同步生成本地主题。

- Typora 内直接编辑 Markdown，主题提供编辑时的排版。
- 使用 `#`、`##`、`###` 组织章节，插入 `[TOC]` 生成目录。
- 表格、任务列表、代码块、数学公式和 Mermaid 图表使用 Typora 对应语法。
- VLOOK 的增强导航、演示及主题切换等交互在导出的 HTML 中使用，具体语法参考官方使用攻略。
- 导出文档联网加载本站的 CSS 和 JS，字体直接使用阅读设备的系统字体。
- 主题精简为 `Vlook Live Hope`（自动明暗）、`Vlook Live Hope Light`（浅色）、`Vlook Live Hope Dark`（深色）。
- 已精简其余主题、调试映射和网络字体包，导出页面的字体切换入口已隐藏。旧字体选择会自动恢复为系统字体，旧版 `fs-*-min.css` 地址通过轻量兼容样式继续工作。

## 性能优化

三个 Hope 主题采用本地完整样式，编辑时无需请求 GitHub Pages。常用光标使用系统样式，已移除对应的内嵌光标图片及已停用的可选字体声明。纯色背景直接绘制在阅读区域，编辑区的固定背景层和上下渐隐遮罩已移除。装饰动画、CSS 过渡和界面背景模糊已停用，加载反馈、媒体播放和导出交互继续使用各自的功能逻辑。

本次三个在线 CSS 合计从 1,376,660 字节降至 1,165,588 字节，减少约 15.3%。本地主题各增加一条侧栏标识规则，旧的重复覆盖文件精简为注释。实际 CPU、内存及长文档滚动速度还会受到 Typora、图片、公式和图表数量影响，上述体积变化来自文件测量。

## 部署与维护

### 稳定性保护

在线导出的语言包、剪贴板、SVG 和主插件按依赖顺序执行，同时保留并行下载，避免网络时序变化导致主插件提前启动。URL 参数中的错误百分号编码会被跳过，其余参数继续解析，值中的等号也会完整保留。加载失败会在浏览器控制台标明对应资源；在线导出的增强功能仍需要联网。

主题生成先读取并校验三个源文件及外观覆盖规则，再通过临时文件和原子替换写入各个完整 CSS，避免读到写入一半的单个文件。使用明确的 UTF-8 编码；未变化的主题不会重复写入。更新源文件后运行 `python3 scripts/sync-typora-themes.py`，使用 `python3 scripts/sync-typora-themes.py --check` 可只读检查同步情况。替换是逐文件进行的，如中断后检查未通过，重新运行生成命令即可。

发布前会自动执行主题一致性检查及启动、参数解析和文件生成的回归测试，失败时停止发布。本地可运行：

```sh
python3 scripts/sync-typora-themes.py --check
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/start.test.cjs
```

GitHub Pages 通过 `.github/workflows/pages.yml` 从 `main` 分支根目录发布，`.nojekyll` 保证资源直接托管。
发布流程为资源同步预留 30 分钟，适用于默认 10 分钟部署等待超时的情况。
仓库设置 → Pages → Source 应选择 GitHub Actions。
`V2026.10.1/` 存放 Hope 三个版本的主题 CSS、插件 JS、语言包和旧字体地址的兼容样式，`typora-themes/` 提供 Hope 三个本地完整主题及兼容覆盖文件。
升级时保留旧版本资源目录，将新版本主题和插件配套上传，并检查系统字体适配，并同步更新本地主题与导出配置。

VLOOK 遵循 MIT 许可，见 LICENSE。

系统字体适配在 `vlook-min.js` 的字体初始化、应用和 WebFont 加载逻辑中统一使用 `local`。升级插件时需保留这三处适配及 `customizations/hope.css` 的界面覆盖规则。
