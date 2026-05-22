# Cline 智能编程助手 - 内网安装操作手册

## 一、概述

本手册指导如何在完全隔离的内网环境中，为 IntelliJ IDEA、PyCharm、VS Code 三种 IDE 安装 Cline 智能编程插件，并连接内网部署的 vLLM 大模型服务。

### 环境要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Windows 10 64位（企业版 LTSC 及以上） |
| 内存 | 16GB 及以上 |
| 网络 | 内网环境，需能访问 vLLM 模型服务器 |

### 版本兼容对照表

| IDE | IDE 版本 | Cline 插件版本 | 插件格式 |
|-----|---------|--------------|---------|
| VS Code | 1.90.0 | 最新版（3.x） | `.vsix` |
| IntelliJ IDEA Community | 2024.2.6 | 1.1.50 | `.zip` + JAR 后端 |
| PyCharm Community | 2024.2.6 | 1.1.50 | `.zip` + JAR 后端 |

### Cline 插件 IDE 版本适配范围

| IDE | Cline 版本 | IDE 最低版本 | IDE 最高版本 | 来源依据 |
|-----|-----------|-----------|-----------|---------|
| VS Code | 3.x（最新） | 1.84.0 | 无上限（最新均可） | GitHub package.json: `"vscode": "^1.84.0"` |
| VS Code | 2.x（旧版） | 1.84.0 | 无上限 | 同上 |
| IntelliJ IDEA | 1.1.50 | 2024.2 | 2025.3.5 | JetBrains Marketplace Compatibility Range |
| IntelliJ IDEA | 1.1.51+ | 2025.1 | 2026.2 | JetBrains Marketplace Compatibility Range |
| PyCharm | 1.1.50 | 2024.2 | 2025.3.5 | 与 IDEA 共用同一插件，兼容范围相同 |
| PyCharm | 1.1.51+ | 2025.1 | 2026.2 | 与 IDEA 共用同一插件，兼容范围相同 |

> 说明：本项目使用 Cline VS Code 版 3.x + VS Code 1.90.0，JetBrains 版 1.1.50 + IDEA/PyCharm 2024.2.6。

---

## 〇、外网下载步骤（需在能联网的电脑上操作）

> 以下所有操作在**能访问外网的电脑**上完成，下载后通过 U 盘拷贝到内网。

### 下载文件总览

| # | 文件 | 大小(约) | 用途 |
|---|------|---------|------|
| 1 | VS Code 安装包 | ~98 MB | VS Code IDE |
| 2 | Cline VS Code 插件 | ~8 MB | VS Code 用的 Cline |
| 3 | IntelliJ IDEA 社区版 | ~880 MB | IDEA IDE |
| 4 | PyCharm 社区版 | ~500 MB | PyCharm IDE |
| 5 | Cline JetBrains 插件 | ~194 MB | IDEA/PyCharm 用的 Cline |
| 6 | Cline JAR 后端包 | 已有 | IDEA/PyCharm 后端服务 |

### 1. 下载 VS Code 1.90.0

打开浏览器，粘贴以下地址直接下载：

```
https://update.code.visualstudio.com/1.90.0/win32-x64/stable
```

下载得到：`VSCodeSetup-x64-1.90.0.exe`

### 2. 下载 Cline VS Code 插件（.vsix）

打开浏览器，粘贴以下地址：

```
https://marketplace.visualstudio.com/_apis/public/gallery/publishers/saoudrizwan/vsextensions/claude-dev/latest/vspackage
```

下载得到的文件可能叫 `Microsoft.VisualStudio.Services.VSIXPackage`，将其**重命名**为：

```
cline-latest.vsix
```

### 3. 下载 IntelliJ IDEA Community 2024.2.6

打开浏览器访问：

```
https://www.jetbrains.com/idea/download/other/
```

操作步骤：
1. 页面向下滚动，找到 **"Version 2024.2"** 区域
2. 找到 **"2024.2.6"** 行
3. 点击 **Windows** 下面的 `.zip` 链接下载

下载得到：`ideaIC-2024.2.6.win.zip`

### 4. 下载 PyCharm Community 2024.2.6

打开浏览器访问：

```
https://www.jetbrains.com/pycharm/download/other/
```

操作步骤：
1. 页面向下滚动，找到 **"Version 2024.2"** 区域
2. 找到 **"2024.2.6"** 行
3. 点击 **Windows** 下面的 `.exe` 链接下载

下载得到：`pycharm-community-2024.2.6.exe`

### 5. 下载 Cline JetBrains 插件（.zip）

打开浏览器访问：

```
https://plugins.jetbrains.com/plugin/28247-cline/versions/stable
```

操作步骤：
1. 在版本列表中找到 **"1.1.50"**（发布日期 Mar 21, 2026）
2. 点击右边的 **"Download"** 链接

下载得到：`cline-1.1.50.zip`

### 6. Cline JAR 后端包

已由同事提供（`lib/` 文件夹，含 cline-1.1.50.jar 等 35 个 jar 文件），无需额外下载。

### 下载完成后的文件清单

确认 U 盘中包含以下文件：

```
U盘根目录/
├── VSCodeSetup-x64-1.90.0.exe
├── cline-latest.vsix
├── ideaIC-2024.2.6.win.zip
├── pycharm-community-2024.2.6.exe
├── cline-1.1.50.zip
└── lib/
    ├── cline-1.1.50.jar
    ├── guava-32.1.3-jre.jar
    ├── grpc-core-1.64.0.jar
    ├── grpc-api-1.64.0.jar
    ├── grpc-services-1.64.0.jar
    ├── grpc-okhttp-1.64.0.jar
    ├── protobuf-java-3.25.1.jar
    ├── proto-google-common-protos-2.29.0.jar
    ├── gson-2.10.1.jar
    ├── jsoup-1.17.2.jar
    ├── okio-jvm-3.4.0.jar
    ├── kotlin-stdlib-1.8.0.jar
    ├── kotlin-stdlib-common-1.8.0.jar
    └── checker-qual-3.37.0.jar
```

全部确认后，将 U 盘插入内网电脑，按下文步骤进行安装。

---

## 二、VS Code 安装 Cline（详细图文步骤）

### 步骤 1：安装 VS Code

1. 将 U 盘中的 `VSCodeSetup-x64-1.90.0.exe` 复制到内网电脑桌面
2. 双击 `VSCodeSetup-x64-1.90.0.exe`
3. 弹出安装向导，点击 **"我同意此协议"** → 点击 **"下一步"**
4. 选择安装位置（默认即可，或改为 `D:\Program Files\Microsoft VS Code\`）→ 点击 **"下一步"**
5. 在"选择附加任务"页面，**勾选以下选项**：
   - [x] 将"通过 Code 打开"操作添加到 Windows 资源管理器文件上下文菜单
   - [x] 将"通过 Code 打开"操作添加到 Windows 资源管理器目录上下文菜单
   - [x] 将 Code 注册为受支持的文件类型的编辑器
   - [x] 添加到 PATH（重启后生效）
6. 点击 **"安装"** → 等待安装完成
7. 勾选 **"启动 Visual Studio Code"** → 点击 **"完成"**

### 步骤 2：安装 Cline 插件

1. VS Code 启动后，你会看到主界面
2. 按下键盘快捷键 `Ctrl + Shift + P`
   - 屏幕顶部中央会弹出一个输入框（命令面板）
3. 在输入框中输入：`Install from VSIX`
4. 在下方出现的列表中，点击 **"Extensions: Install from VSIX..."**
5. 弹出文件选择窗口
6. 导航到 U 盘（或你复制文件的位置），选择 `cline-latest.vsix`
7. 点击 **"安装"**
8. 等待右下角弹出提示 **"Extension 'Cline' v3.x.x was successfully installed"**
9. 点击右下角的 **"Reload"（重新加载）** 按钮，或关闭 VS Code 后重新打开

### 步骤 3：验证 Cline 安装成功

1. 重新打开 VS Code 后，看左侧边栏（最左边的图标列）
2. 你应该能看到一个 **机器人图标**（Cline 图标）
3. 如果看不到，点击左侧边栏最下面的 **"..."（更多）** 按钮，在列表中勾选 **"Cline"**
4. 点击 Cline 图标，右侧会展开 Cline 面板

### 步骤 4：配置 Cline 连接 vLLM 模型

1. 点击左侧 Cline 图标，打开 Cline 面板
2. 首次打开会提示你配置 API，点击进入设置页面
3. 按以下内容逐项填写：

   **API Provider（API 提供者）：**
   - 点击下拉框，选择 **"OpenAI Compatible"**

   **Base URL（接口地址）：**
   - 输入框中填写：`http://<vLLM服务器IP>:9992/v1`
   - 例如：`http://10.129.128.41:9992/v1`

   **API Key（密钥）：**
   - 输入框中填写：`sk-any`
   - （vLLM 默认不校验密钥，任意填写即可）

   **Model（模型名称）：**
   - 输入框中填写：`czcb-coder`
   - （以实际部署的模型名为准）

4. 点击 **"Save"（保存）** 或配置自动保存

### 步骤 5：测试 Cline 是否正常工作

1. 在 Cline 面板的对话输入框中，输入：
   ```
   请用 Python 写一个 hello world
   ```
2. 按回车发送
3. 如果 Cline 正常返回代码回复，说明安装配置**全部成功**
4. 如果显示错误，参见本文档第六章"常见问题排查"

---

## 三、IntelliJ IDEA 安装 Cline（详细图文步骤）

### 步骤 1：安装 IntelliJ IDEA

1. 将 U 盘中的 `ideaIC-2024.2.6.win.zip` 复制到内网电脑（如 `D:\`）
2. 右键点击该 zip 文件 → 选择 **"解压到当前文件夹"** 或 **"解压到 ideaIC-2024.2.6.win\"**
3. 解压完成后，打开解压出的文件夹，找到 `bin` 子目录
4. 在 `bin\` 目录中，双击 **`idea64.exe`** 启动 IDEA
5. 首次启动会弹出欢迎页面：
   - 如果弹出 "Import Settings"，选择 **"Do not import settings"** → 点击 **"OK"**
   - 同意用户协议
   - 选择 UI 主题（推荐 Darcula 暗色主题）
   - 点击 **"Start using IntelliJ IDEA"**

### 步骤 2：安装 Cline 插件

1. 在 IDEA 主界面中，点击顶部菜单栏的 **"File"（文件）**
2. 在下拉菜单中，点击 **"Settings..."（设置）**
   - 快捷键：`Ctrl + Alt + S`
3. 弹出 Settings 窗口，在左侧导航栏中找到并点击 **"Plugins"（插件）**
4. 在 Plugins 页面的顶部，点击 **齿轮图标 ⚙**（位于搜索框右侧）
5. 在弹出的菜单中，点击 **"Install Plugin from Disk..."（从磁盘安装插件）**
6. 弹出文件选择窗口
7. 导航到 U 盘（或你复制文件的位置），选择 **`cline-1.1.50.zip`** 文件
8. 点击 **"OK"**
9. 等待安装完成，Plugins 列表中会出现 "Cline" 条目
10. 点击 Settings 窗口底部的 **"OK"** 关闭设置
11. IDEA 会提示需要重启，点击 **"Restart IDE"（重启 IDE）**

### 步骤 3：部署 Cline 后端服务（JAR 包）

> 注意：Cline JetBrains 插件安装后通常会自动管理后端 JAR 的启动。请先完成步骤 4 的配置，如果能正常使用则无需手动操作本步骤。只有在插件无法正常通信时，才需要手动部署。

#### 3.1 确认 Java 环境

1. 按 `Win + R`，输入 `cmd`，按回车打开命令提示符
2. 输入以下命令并回车：
   ```cmd
   java -version
   ```
3. 如果显示类似 `java version "11.0.x"` 或 `openjdk version "17.0.x"`，说明 Java 环境正常
4. 如果显示 `'java' 不是内部或外部命令`，需要先安装 JDK：
   - 从 U 盘获取 JDK 安装包（如 `jdk-17_windows-x64_bin.exe`）
   - 安装后重新打开 CMD 验证

#### 3.2 放置 JAR 文件

1. 在内网电脑上创建目录：`D:\cline-server\lib\`
2. 将 U 盘中 `lib/` 文件夹里的**所有 JAR 文件**复制到 `D:\cline-server\lib\`
3. 确认目录中包含 `cline-1.1.50.jar` 以及其他所有依赖 jar

#### 3.3 手动启动后端服务（仅在自动启动失败时使用）

1. 按 `Win + R`，输入 `cmd`，按回车
2. 执行以下命令：
   ```cmd
   cd /d D:\cline-server\lib
   java -cp "*" com.cline.server.Main
   ```
3. 如果启动成功，命令行会显示类似 `Server started on port xxxx` 的信息
4. **保持此 CMD 窗口打开**（关闭则服务停止）

### 步骤 4：配置 Cline 连接 vLLM 模型

1. IDEA 重启后，在右侧边栏或底部工具栏中找到 **"Cline"** 面板标签
   - 如果找不到：点击菜单 **"View"** → **"Tool Windows"** → **"Cline"**
2. 点击打开 Cline 面板
3. 首次打开会提示配置，按以下内容填写：

   **API Provider（API 提供者）：**
   - 选择 **"OpenAI Compatible"**

   **Base URL（接口地址）：**
   - 填写：`http://<vLLM服务器IP>:9992/v1`
   - 例如：`http://10.129.128.41:9992/v1`

   **API Key（密钥）：**
   - 填写：`sk-any`

   **Model（模型名称）：**
   - 填写：`czcb-coder`

4. 保存配置

### 步骤 5：测试

1. 在 Cline 面板的对话输入框中，输入：
   ```
   请用 Java 写一个 hello world
   ```
2. 按回车发送
3. 正常返回代码即表示安装成功

---

## 四、PyCharm 安装 Cline（详细图文步骤）

### 步骤 1：安装 PyCharm

1. 将 U 盘中的 `pycharm-community-2024.2.6.exe` 复制到内网电脑桌面
2. 双击运行安装包
3. 弹出安装向导，点击 **"Next"（下一步）**
4. 选择安装位置（默认即可，或改为 `D:\Program Files\JetBrains\PyCharm Community\`）→ 点击 **"Next"**
5. 在"Installation Options"页面，**勾选以下选项**：
   - [x] Create Desktop Shortcut（创建桌面快捷方式）→ 选 64-bit launcher
   - [x] Add "Open Folder as Project" to context menu
   - [x] Add launchers dir to the PATH
   - .py → 勾选（关联 .py 文件）
6. 点击 **"Next"** → 点击 **"Install"（安装）**
7. 等待安装完成
8. 勾选 **"Run PyCharm Community Edition"** → 点击 **"Finish"**
9. 首次启动：
   - 如果弹出 "Import Settings"，选择 **"Do not import settings"** → 点击 **"OK"**
   - 同意用户协议
   - 选择 UI 主题
   - 点击 **"Start using PyCharm"**

### 步骤 2：安装 Cline 插件

1. 在 PyCharm 主界面中，点击顶部菜单栏的 **"File"（文件）**
2. 在下拉菜单中，点击 **"Settings..."（设置）**
   - 快捷键：`Ctrl + Alt + S`
3. 弹出 Settings 窗口，在左侧导航栏中找到并点击 **"Plugins"（插件）**
4. 在 Plugins 页面的顶部，点击 **齿轮图标 ⚙**（位于搜索框右侧）
5. 在弹出的菜单中，点击 **"Install Plugin from Disk..."（从磁盘安装插件）**
6. 弹出文件选择窗口
7. 导航到 U 盘（或你复制文件的位置），选择 **`cline-1.1.50.zip`** 文件
   - 注意：这与 IDEA 使用的是**同一个文件**
8. 点击 **"OK"**
9. 等待安装完成，Plugins 列表中会出现 "Cline" 条目
10. 点击 Settings 窗口底部的 **"OK"** 关闭设置
11. PyCharm 会提示需要重启，点击 **"Restart IDE"（重启 IDE）**

### 步骤 3：部署 Cline 后端服务

与 IDEA 共用同一套 JAR 后端服务：

- 如果已按第三章步骤 3 部署过 → 无需重复操作
- 如果尚未部署 → 参照第三章步骤 3 的 3.1 ~ 3.3 执行

### 步骤 4：配置 Cline 连接 vLLM 模型

1. PyCharm 重启后，在右侧边栏或底部工具栏中找到 **"Cline"** 面板标签
   - 如果找不到：点击菜单 **"View"** → **"Tool Windows"** → **"Cline"**
2. 点击打开 Cline 面板
3. 按以下内容填写配置：

   **API Provider（API 提供者）：**
   - 选择 **"OpenAI Compatible"**

   **Base URL（接口地址）：**
   - 填写：`http://<vLLM服务器IP>:9992/v1`
   - 例如：`http://10.129.128.41:9992/v1`

   **API Key（密钥）：**
   - 填写：`sk-any`

   **Model（模型名称）：**
   - 填写：`czcb-coder`

4. 保存配置

### 步骤 5：测试

1. 在 Cline 面板的对话输入框中，输入：
   ```
   请用 Python 写一个计算斐波那契数列的函数
   ```
2. 按回车发送
3. 正常返回代码即表示安装成功

---

## 五、vLLM 模型服务管理

### 启动 vLLM 服务

在 GPU 服务器上通过 SSH 终端执行：

```bash
# 1. 先停掉占 GPU 的其他服务（如 comfyui）
docker stop comfyui-server

# 2. 确认 GPU 已释放
nvidia-smi

# 3. 启动 vLLM 容器
docker start czcb-coder

# 4. 查看启动日志（等待模型加载完成）
docker logs -f czcb-coder --tail 30
```

看到 `Uvicorn running on http://0.0.0.0:8000` 类似信息后，说明服务就绪。

### 验证 vLLM 服务

```bash
curl http://127.0.0.1:9992/v1/models
```

正常返回：
```json
{"data":[{"id":"czcb-coder","object":"model",...}]}
```

### 停止 vLLM 服务

```bash
docker stop czcb-coder
```

---

## 六、常见问题排查

| # | 问题描述 | 可能原因 | 解决方法 |
|---|---------|---------|---------|
| 1 | VS Code 安装插件后左侧没有 Cline 图标 | 未重启 VS Code | 关闭 VS Code 后重新打开 |
| 2 | VS Code 命令面板找不到 "Install from VSIX" | 输入不完整 | 输入 `vsix` 即可看到选项 |
| 3 | IDEA/PyCharm "Install Plugin from Disk" 灰色不可点 | 齿轮图标点错位置 | 确认点的是 Plugins 页面右上角的齿轮，不是其他位置 |
| 4 | 安装插件后 IDEA 提示版本不兼容 | IDE 版本过低或过高 | 确认 IDEA/PyCharm 版本为 2024.2.x |
| 5 | Cline 面板显示"连接超时" | vLLM 服务未启动 | 在服务器上执行 `docker start czcb-coder`，等待 1-5 分钟 |
| 6 | Cline 面板显示 "Connection reset by peer" | 模型正在加载中 | 等待 3-5 分钟后重新尝试 |
| 7 | "Engine initialization failed" | GPU 被 ComfyUI 等其他容器占用 | 先执行 `docker stop comfyui-server`，再启动 vLLM |
| 8 | IDEA/PyCharm 中 Cline 面板完全无响应 | 后端 JAR 服务未启动 | 参照第三章步骤 3.3 手动启动 |
| 9 | 提示 "java 不是内部或外部命令" | 未安装 Java | 需额外获取 JDK 安装包并安装 |
| 10 | Base URL 填什么？ | 不确定服务器地址 | 问管理员获取 vLLM 服务器 IP，端口默认 9992 |

---

## 七、注意事项

1. **内存管理**：本机 16GB 内存有限，建议同一时间只运行一个 IDE
2. **IDEA/PyCharm 内存配置**：启动后通过菜单 `Help` → `Change Memory Settings` 设为 **2048 MB**
3. **vLLM 与 ComfyUI 冲突**：vLLM 需要独占 8 张 GPU，不能与 ComfyUI 同时运行
4. **插件更新**：内网环境下插件不会自动更新，后续升级需重新从外网获取安装包
5. **数据安全**：Cline 会将代码片段发送给 AI 模型，请勿在对话中包含密码、密钥等敏感信息
6. **保持后端运行**：如果手动启动了 JAR 后端服务的 CMD 窗口，使用期间请勿关闭

---

## 附录：快速参考卡片

### VS Code 快速配置

```
安装：Ctrl+Shift+P → "Install from VSIX" → 选 .vsix 文件
配置：Provider=OpenAI Compatible | URL=http://IP:9992/v1 | Key=sk-any | Model=czcb-coder
```

### IDEA / PyCharm 快速配置

```
安装：File → Settings → Plugins → ⚙ → Install Plugin from Disk → 选 .zip 文件
配置：Provider=OpenAI Compatible | URL=http://IP:9992/v1 | Key=sk-any | Model=czcb-coder
```
