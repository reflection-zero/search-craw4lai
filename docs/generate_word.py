"""将 Cline 安装操作手册 Markdown 转为 Word 文档"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re

doc = Document()

# 设置默认字体
style = doc.styles['Normal']
font = style.font
font.name = '微软雅黑'
font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

# 设置页边距
sections = doc.sections
for section in sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)


def add_heading(text, level):
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return heading


def add_para(text, bold=False, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Cm(1)
    run = p.add_run(text)
    run.bold = bold
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return p


def add_code_block(lines):
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.5)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(line)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)


def add_table(headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header row
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.name = '微软雅黑'
        run.font.size = Pt(9)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    # Data rows
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.name = '微软雅黑'
            run.font.size = Pt(9)
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    doc.add_paragraph()  # spacing


# ============ 文档内容 ============

# 封面标题
title = doc.add_heading('Cline 智能编程助手', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle = doc.add_heading('内网安装操作手册', level=1)
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
add_para('适用环境：完全隔离内网', bold=True)
add_para('适用 IDE：VS Code / IntelliJ IDEA / PyCharm')
add_para('文档版本：v1.0')
add_para('编写日期：2026年5月')
doc.add_page_break()

# === 一、概述 ===
add_heading('一、概述', 1)
add_para('本手册指导如何在完全隔离的内网环境中，为 IntelliJ IDEA、PyCharm、VS Code 三种 IDE 安装 Cline 智能编程插件，并连接内网部署的 vLLM 大模型服务。')
doc.add_paragraph()

add_heading('环境要求', 2)
add_table(
    ['项目', '要求'],
    [
        ['操作系统', 'Windows 10 64位（企业版 LTSC 及以上）'],
        ['内存', '16GB 及以上'],
        ['网络', '内网环境，需能访问 vLLM 模型服务器'],
    ]
)

add_heading('版本兼容对照表', 2)
add_table(
    ['IDE', 'IDE 版本', 'Cline 插件版本', '插件格式'],
    [
        ['VS Code', '1.90.0', '最新版（3.x）', '.vsix'],
        ['IntelliJ IDEA Community', '2024.2.6', '1.1.50', '.zip + JAR 后端'],
        ['PyCharm Community', '2024.2.6', '1.1.50', '.zip + JAR 后端'],
    ]
)

add_heading('Cline 插件 IDE 版本适配范围', 2)
add_table(
    ['IDE', 'Cline 版本', 'IDE 最低版本', 'IDE 最高版本', '来源依据'],
    [
        ['VS Code', '3.x（最新）', '1.84.0', '无上限（最新均可）', 'GitHub package.json: "vscode": "^1.84.0"'],
        ['VS Code', '2.x（旧版）', '1.84.0', '无上限', '同上'],
        ['IntelliJ IDEA', '1.1.50', '2024.2', '2025.3.5', 'JetBrains Marketplace Compatibility Range'],
        ['IntelliJ IDEA', '1.1.51+', '2025.1', '2026.2', 'JetBrains Marketplace Compatibility Range'],
        ['PyCharm', '1.1.50', '2024.2', '2025.3.5', '与 IDEA 共用同一插件，兼容范围相同'],
        ['PyCharm', '1.1.51+', '2025.1', '2026.2', '与 IDEA 共用同一插件，兼容范围相同'],
    ]
)
add_para('说明：本项目使用 Cline VS Code 版 3.x + VS Code 1.90.0，JetBrains 版 1.1.50 + IDEA/PyCharm 2024.2.6。')

doc.add_page_break()

# === 〇、外网下载步骤 ===
add_heading('〇、外网下载步骤（需在能联网的电脑上操作）', 1)
add_para('以下所有操作在能访问外网的电脑上完成，下载后通过 U 盘拷贝到内网。', bold=True)
doc.add_paragraph()

add_heading('下载文件总览', 2)
add_table(
    ['#', '文件', '大小(约)', '用途'],
    [
        ['1', 'VS Code 安装包', '~98 MB', 'VS Code IDE'],
        ['2', 'Cline VS Code 插件', '~8 MB', 'VS Code 用的 Cline'],
        ['3', 'IntelliJ IDEA 社区版', '~880 MB', 'IDEA IDE'],
        ['4', 'PyCharm 社区版', '~500 MB', 'PyCharm IDE'],
        ['5', 'Cline JetBrains 插件', '~194 MB', 'IDEA/PyCharm 用的 Cline'],
        ['6', 'Cline JAR 后端包', '已有', 'IDEA/PyCharm 后端服务'],
    ]
)

add_heading('1. 下载 VS Code 1.90.0', 2)
add_para('打开浏览器，粘贴以下地址直接下载：')
add_code_block(['https://update.code.visualstudio.com/1.90.0/win32-x64/stable'])
add_para('下载得到：VSCodeSetup-x64-1.90.0.exe')

add_heading('2. 下载 Cline VS Code 插件（.vsix）', 2)
add_para('打开浏览器，粘贴以下地址：')
add_code_block(['https://marketplace.visualstudio.com/_apis/public/gallery/publishers/saoudrizwan/vsextensions/claude-dev/latest/vspackage'])
add_para('下载得到的文件可能叫 Microsoft.VisualStudio.Services.VSIXPackage，将其重命名为：')
add_code_block(['cline-latest.vsix'])

add_heading('3. 下载 IntelliJ IDEA Community 2024.2.6', 2)
add_para('打开浏览器访问：')
add_code_block(['https://www.jetbrains.com/idea/download/other/'])
add_para('操作步骤：')
add_para('1. 页面向下滚动，找到 "Version 2024.2" 区域', indent=True)
add_para('2. 找到 "2024.2.6" 行', indent=True)
add_para('3. 点击 Windows 下面的 .zip 链接下载', indent=True)
add_para('下载得到：ideaIC-2024.2.6.win.zip')

add_heading('4. 下载 PyCharm Community 2024.2.6', 2)
add_para('打开浏览器访问：')
add_code_block(['https://www.jetbrains.com/pycharm/download/other/'])
add_para('操作步骤：')
add_para('1. 页面向下滚动，找到 "Version 2024.2" 区域', indent=True)
add_para('2. 找到 "2024.2.6" 行', indent=True)
add_para('3. 点击 Windows 下面的 .exe 链接下载', indent=True)
add_para('下载得到：pycharm-community-2024.2.6.exe')

add_heading('5. 下载 Cline JetBrains 插件（.zip）', 2)
add_para('打开浏览器访问：')
add_code_block(['https://plugins.jetbrains.com/plugin/28247-cline/versions/stable'])
add_para('操作步骤：')
add_para('1. 在版本列表中找到 "1.1.50"（发布日期 Mar 21, 2026）', indent=True)
add_para('2. 点击右边的 "Download" 链接', indent=True)
add_para('下载得到：cline-1.1.50.zip')

add_heading('6. Cline JAR 后端包', 2)
add_para('已由同事提供（lib/ 文件夹，含 cline-1.1.50.jar 等 35 个 jar 文件），无需额外下载。')

add_heading('下载完成后的 U 盘文件清单', 2)
add_code_block([
    'U盘根目录/',
    '├── VSCodeSetup-x64-1.90.0.exe',
    '├── cline-latest.vsix',
    '├── ideaIC-2024.2.6.win.zip',
    '├── pycharm-community-2024.2.6.exe',
    '├── cline-1.1.50.zip',
    '└── lib/',
    '    ├── cline-1.1.50.jar',
    '    ├── guava-32.1.3-jre.jar',
    '    ├── grpc-core-1.64.0.jar',
    '    ├── ... (其他依赖jar)',
    '    └── checker-qual-3.37.0.jar',
])
add_para('全部确认后，将 U 盘插入内网电脑，按下文步骤进行安装。', bold=True)

doc.add_page_break()

# === 二、VS Code 安装 Cline ===
add_heading('二、VS Code 安装 Cline', 1)

add_heading('步骤 1：安装 VS Code', 2)
add_para('1. 将 U 盘中的 VSCodeSetup-x64-1.90.0.exe 复制到内网电脑桌面')
add_para('2. 双击 VSCodeSetup-x64-1.90.0.exe')
add_para('3. 弹出安装向导，点击 "我同意此协议" → 点击 "下一步"')
add_para('4. 选择安装位置（默认即可）→ 点击 "下一步"')
add_para('5. 在"选择附加任务"页面，建议勾选以下选项：')
add_para('    - 将"通过 Code 打开"添加到资源管理器上下文菜单', indent=True)
add_para('    - 将 Code 注册为受支持的文件类型的编辑器', indent=True)
add_para('    - 添加到 PATH（重启后生效）', indent=True)
add_para('6. 点击 "安装" → 等待安装完成')
add_para('7. 勾选 "启动 Visual Studio Code" → 点击 "完成"')

add_heading('步骤 2：安装 Cline 插件', 2)
add_para('1. VS Code 启动后，按下键盘快捷键 Ctrl + Shift + P')
add_para('2. 屏幕顶部中央会弹出一个输入框（命令面板）')
add_para('3. 在输入框中输入：Install from VSIX')
add_para('4. 在下方出现的列表中，点击 "Extensions: Install from VSIX..."')
add_para('5. 弹出文件选择窗口，导航到 U 盘，选择 cline-latest.vsix')
add_para('6. 点击 "安装"')
add_para('7. 等待右下角弹出提示安装成功')
add_para('8. 点击右下角的 "Reload"（重新加载）按钮，或关闭 VS Code 后重新打开')

add_heading('步骤 3：验证安装成功', 2)
add_para('1. 重新打开 VS Code 后，看左侧边栏（最左边的图标列）')
add_para('2. 应该能看到一个机器人图标（Cline 图标）')
add_para('3. 如果看不到，点击左侧边栏最下面的 "..."（更多）按钮，勾选 "Cline"')
add_para('4. 点击 Cline 图标，右侧会展开 Cline 面板')

add_heading('步骤 4：配置 Cline 连接 vLLM 模型', 2)
add_para('1. 点击左侧 Cline 图标，打开 Cline 面板')
add_para('2. 首次打开会提示你配置 API，进入设置页面')
add_para('3. 按以下内容逐项填写：')
add_table(
    ['配置项', '填写内容'],
    [
        ['API Provider', 'OpenAI Compatible（点下拉框选择）'],
        ['Base URL', 'http://<vLLM服务器IP>:9992/v1'],
        ['API Key', 'sk-any（任意填写，vLLM不校验）'],
        ['Model', 'czcb-coder（以实际模型名为准）'],
    ]
)
add_para('4. 点击 "Save"（保存）或配置自动保存')

add_heading('步骤 5：测试', 2)
add_para('1. 在 Cline 面板的对话输入框中，输入：请用 Python 写一个 hello world')
add_para('2. 按回车发送')
add_para('3. 如果正常返回代码回复，说明安装配置全部成功')

doc.add_page_break()

# === 三、IntelliJ IDEA 安装 Cline ===
add_heading('三、IntelliJ IDEA 安装 Cline', 1)

add_heading('步骤 1：安装 IntelliJ IDEA', 2)
add_para('1. 将 U 盘中的 ideaIC-2024.2.6.win.zip 复制到内网电脑（如 D:\\）')
add_para('2. 右键点击该 zip 文件 → 选择 "解压到当前文件夹" 或 "解压到 ideaIC-2024.2.6.win\\"')
add_para('3. 解压完成后，打开解压出的文件夹，找到 bin 子目录')
add_para('4. 在 bin\\ 目录中，双击 idea64.exe 启动 IDEA')
add_para('5. 首次启动设置：')
add_para('    - "Import Settings" → 选择 "Do not import settings" → OK', indent=True)
add_para('    - 同意用户协议', indent=True)
add_para('    - 选择 UI 主题（推荐 Darcula 暗色主题）', indent=True)
add_para('    - 点击 "Start using IntelliJ IDEA"', indent=True)

add_heading('步骤 2：安装 Cline 插件', 2)
add_para('1. 在 IDEA 主界面，点击顶部菜单栏 "File"（文件）')
add_para('2. 点击 "Settings..."（设置），或按快捷键 Ctrl + Alt + S')
add_para('3. 弹出 Settings 窗口，左侧导航栏中点击 "Plugins"（插件）')
add_para('4. 在 Plugins 页面顶部，点击齿轮图标（位于搜索框右侧）')
add_para('5. 在弹出菜单中，点击 "Install Plugin from Disk..."（从磁盘安装插件）')
add_para('6. 弹出文件选择窗口，选择 cline-1.1.50.zip 文件')
add_para('7. 点击 "OK"')
add_para('8. 等待安装完成，Plugins 列表中出现 "Cline" 条目')
add_para('9. 点击 Settings 窗口底部 "OK" 关闭设置')
add_para('10. IDEA 提示需要重启，点击 "Restart IDE"（重启 IDE）')

add_heading('步骤 3：部署 Cline 后端服务（JAR 包）', 2)
add_para('说明：Cline JetBrains 插件安装后通常会自动管理后端 JAR 的启动。请先完成步骤 4 配置，如果能正常使用则无需本步骤。只有在插件无法正常通信时才需手动部署。', bold=True)
doc.add_paragraph()

add_para('3.1 确认 Java 环境', bold=True)
add_para('1. 按 Win + R，输入 cmd，回车打开命令提示符')
add_para('2. 输入以下命令并回车：')
add_code_block(['java -version'])
add_para('3. 如果显示 java version "11.0.x" 或 openjdk version "17.0.x"，说明正常')
add_para('4. 如果显示 "java 不是内部或外部命令"，需先安装 JDK')
doc.add_paragraph()

add_para('3.2 放置 JAR 文件', bold=True)
add_para('1. 在内网电脑上创建目录：D:\\cline-server\\lib\\')
add_para('2. 将 U 盘中 lib/ 文件夹里的所有 JAR 文件复制到 D:\\cline-server\\lib\\')
add_para('3. 确认目录中包含 cline-1.1.50.jar 以及其他所有依赖 jar')
doc.add_paragraph()

add_para('3.3 手动启动后端服务（仅在自动启动失败时使用）', bold=True)
add_para('1. 按 Win + R，输入 cmd，回车')
add_para('2. 执行以下命令：')
add_code_block(['cd /d D:\\cline-server\\lib', 'java -cp "*" com.cline.server.Main'])
add_para('3. 如果启动成功，命令行会显示 Server started on port xxxx')
add_para('4. 保持此 CMD 窗口打开（关闭则服务停止）')

add_heading('步骤 4：配置 Cline 连接 vLLM 模型', 2)
add_para('1. IDEA 重启后，在右侧边栏或底部工具栏中找到 "Cline" 面板标签')
add_para('2. 如果找不到：点击菜单 "View" → "Tool Windows" → "Cline"')
add_para('3. 点击打开 Cline 面板，按以下内容填写配置：')
add_table(
    ['配置项', '填写内容'],
    [
        ['API Provider', 'OpenAI Compatible'],
        ['Base URL', 'http://<vLLM服务器IP>:9992/v1'],
        ['API Key', 'sk-any'],
        ['Model', 'czcb-coder'],
    ]
)
add_para('4. 保存配置')

add_heading('步骤 5：测试', 2)
add_para('1. 在 Cline 面板的对话输入框中，输入：请用 Java 写一个 hello world')
add_para('2. 按回车发送')
add_para('3. 正常返回代码即表示安装成功')

doc.add_page_break()

# === 四、PyCharm 安装 Cline ===
add_heading('四、PyCharm 安装 Cline', 1)

add_heading('步骤 1：安装 PyCharm', 2)
add_para('1. 将 U 盘中的 pycharm-community-2024.2.6.exe 复制到内网电脑桌面')
add_para('2. 双击运行安装包')
add_para('3. 弹出安装向导，点击 "Next"（下一步）')
add_para('4. 选择安装位置（默认即可）→ 点击 "Next"')
add_para('5. 在 "Installation Options" 页面，建议勾选：')
add_para('    - Create Desktop Shortcut → 选 64-bit launcher', indent=True)
add_para('    - Add "Open Folder as Project" to context menu', indent=True)
add_para('    - Add launchers dir to the PATH', indent=True)
add_para('    - .py → 勾选（关联 .py 文件）', indent=True)
add_para('6. 点击 "Next" → 点击 "Install"（安装）')
add_para('7. 等待安装完成')
add_para('8. 勾选 "Run PyCharm Community Edition" → 点击 "Finish"')
add_para('9. 首次启动设置：')
add_para('    - "Import Settings" → 选择 "Do not import settings" → OK', indent=True)
add_para('    - 同意用户协议', indent=True)
add_para('    - 选择 UI 主题', indent=True)
add_para('    - 点击 "Start using PyCharm"', indent=True)

add_heading('步骤 2：安装 Cline 插件', 2)
add_para('1. 在 PyCharm 主界面，点击顶部菜单栏 "File"（文件）')
add_para('2. 点击 "Settings..."（设置），或按快捷键 Ctrl + Alt + S')
add_para('3. 弹出 Settings 窗口，左侧导航栏中点击 "Plugins"（插件）')
add_para('4. 在 Plugins 页面顶部，点击齿轮图标（位于搜索框右侧）')
add_para('5. 在弹出菜单中，点击 "Install Plugin from Disk..."（从磁盘安装插件）')
add_para('6. 弹出文件选择窗口，选择 cline-1.1.50.zip 文件（与 IDEA 使用同一个文件）')
add_para('7. 点击 "OK"')
add_para('8. 等待安装完成，Plugins 列表中出现 "Cline" 条目')
add_para('9. 点击 Settings 窗口底部 "OK" 关闭设置')
add_para('10. PyCharm 提示需要重启，点击 "Restart IDE"（重启 IDE）')

add_heading('步骤 3：部署 Cline 后端服务', 2)
add_para('与 IDEA 共用同一套 JAR 后端服务：')
add_para('- 如果已按第三章步骤 3 部署过 → 无需重复操作', indent=True)
add_para('- 如果尚未部署 → 参照第三章步骤 3 的 3.1 ~ 3.3 执行', indent=True)

add_heading('步骤 4：配置 Cline 连接 vLLM 模型', 2)
add_para('1. PyCharm 重启后，在右侧边栏或底部工具栏中找到 "Cline" 面板标签')
add_para('2. 如果找不到：点击菜单 "View" → "Tool Windows" → "Cline"')
add_para('3. 按以下内容填写配置：')
add_table(
    ['配置项', '填写内容'],
    [
        ['API Provider', 'OpenAI Compatible'],
        ['Base URL', 'http://<vLLM服务器IP>:9992/v1'],
        ['API Key', 'sk-any'],
        ['Model', 'czcb-coder'],
    ]
)
add_para('4. 保存配置')

add_heading('步骤 5：测试', 2)
add_para('1. 在 Cline 面板的对话输入框中，输入：请用 Python 写一个计算斐波那契数列的函数')
add_para('2. 按回车发送')
add_para('3. 正常返回代码即表示安装成功')

doc.add_page_break()

# === 五、vLLM 模型服务管理 ===
add_heading('五、vLLM 模型服务管理', 1)

add_heading('启动 vLLM 服务', 2)
add_para('在 GPU 服务器上通过 SSH 终端执行：')
add_code_block([
    '# 1. 先停掉占 GPU 的其他服务（如 comfyui）',
    'docker stop comfyui-server',
    '',
    '# 2. 确认 GPU 已释放',
    'nvidia-smi',
    '',
    '# 3. 启动 vLLM 容器',
    'docker start czcb-coder',
    '',
    '# 4. 查看启动日志（等待模型加载完成）',
    'docker logs -f czcb-coder --tail 30',
])
add_para('看到 Uvicorn running on http://0.0.0.0:8000 类似信息后，说明服务就绪。')

add_heading('验证 vLLM 服务', 2)
add_code_block(['curl http://127.0.0.1:9992/v1/models'])
add_para('正常返回：')
add_code_block(['{"data":[{"id":"czcb-coder","object":"model",...}]}'])

add_heading('停止 vLLM 服务', 2)
add_code_block(['docker stop czcb-coder'])

doc.add_page_break()

# === 六、常见问题排查 ===
add_heading('六、常见问题排查', 1)
add_table(
    ['#', '问题描述', '可能原因', '解决方法'],
    [
        ['1', 'VS Code 安装插件后左侧没有 Cline 图标', '未重启 VS Code', '关闭后重新打开'],
        ['2', 'VS Code 命令面板找不到 Install from VSIX', '输入不完整', '输入 vsix 即可看到选项'],
        ['3', 'IDEA/PyCharm Install Plugin from Disk 灰色', '点错位置', '确认点的是 Plugins 页面右上角齿轮'],
        ['4', '安装插件后提示版本不兼容', 'IDE 版本不对', '确认 IDE 版本为 2024.2.x'],
        ['5', 'Cline 面板显示连接超时', 'vLLM 服务未启动', '服务器上执行 docker start czcb-coder'],
        ['6', 'Connection reset by peer', '模型加载中', '等待 3-5 分钟后重试'],
        ['7', 'Engine initialization failed', 'GPU 被占用', '先 docker stop comfyui-server'],
        ['8', 'IDEA/PyCharm 中 Cline 完全无响应', 'JAR 后端未启动', '参照第三章步骤 3.3 手动启动'],
        ['9', 'java 不是内部或外部命令', '未安装 Java', '需额外获取 JDK 安装包'],
        ['10', '不确定 Base URL 填什么', '不知道服务器地址', '问管理员获取 IP，端口默认 9992'],
    ]
)

doc.add_page_break()

# === 七、注意事项 ===
add_heading('七、注意事项', 1)
add_para('1. 内存管理：本机 16GB 内存有限，建议同一时间只运行一个 IDE')
add_para('2. IDEA/PyCharm 内存配置：启动后通过 Help → Change Memory Settings 设为 2048 MB')
add_para('3. vLLM 与 ComfyUI 冲突：vLLM 需要独占 8 张 GPU，不能与 ComfyUI 同时运行')
add_para('4. 插件更新：内网环境下插件不会自动更新，后续升级需重新从外网获取安装包')
add_para('5. 数据安全：Cline 会将代码片段发送给 AI 模型，请勿在对话中包含密码、密钥等敏感信息')
add_para('6. 保持后端运行：如果手动启动了 JAR 后端服务的 CMD 窗口，使用期间请勿关闭')

doc.add_paragraph()
doc.add_paragraph()

# === 附录 ===
add_heading('附录：快速参考卡片', 1)

add_heading('VS Code 快速配置', 2)
add_code_block([
    '安装：Ctrl+Shift+P → "Install from VSIX" → 选 .vsix 文件',
    '配置：Provider=OpenAI Compatible',
    '      URL=http://<IP>:9992/v1',
    '      Key=sk-any',
    '      Model=czcb-coder',
])

add_heading('IDEA / PyCharm 快速配置', 2)
add_code_block([
    '安装：File → Settings → Plugins → 齿轮 → Install Plugin from Disk → 选 .zip',
    '配置：Provider=OpenAI Compatible',
    '      URL=http://<IP>:9992/v1',
    '      Key=sk-any',
    '      Model=czcb-coder',
])

# 保存文档
output_path = r'd:\a_searcralw\searCrawl-main\docs\Cline插件安装操作手册.docx'
doc.save(output_path)
print(f'Word 文档已生成：{output_path}')
