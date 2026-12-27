# 校园助手 · 学习通 + 到梦空间 一体化（安卓手机端软件）

把两个已有的 Python 程序 —— **学习通任务总结** 和 **到梦空间任务模块** —— 整合成一个统一后端，并配上一个可安装到安卓手机的应用界面（PWA，添加到主屏幕后全屏运行、像原生 App 一样）。

## 一、它是什么

| 模块 | 来源 | 提供的数据 |
| --- | --- | --- |
| 学习通 (xuexitong) | 课表 / 课程进度 / 作业考试截止 | 本周课表、每门课完成度、未过期与已过期的作业/考试 |
| 到梦空间 (dreamspace) | 我的活动 / 报名状态 | 报名中、即将开始报名、我报名的活动及学分信息 |

一个入口、一个端口（默认 8765）、一个手机界面，同时看到两边的内容。

## 二、目录结构

```
campus-assistant/
├─ campus/            统一后端 Python 包
│  ├─ config.py       统一配置（端口、两个子模块所在目录）
│  ├─ modules.py      定位并复用两个原程序（不改动其源码）
│  ├─ aggregator.py   合并两模块数据为统一 JSON
│  ├─ server.py       统一 HTTP 服务 + PWA 静态服务
│  └─ __init__.py     统一入口 fetch_cached / fetch_all / serve
├─ web/               安卓手机端 PWA（index.html / app.js / style.css / sw.js / manifest / icons）
├─ android/           原生安卓工程（Kotlin + WebView），详见 android/README.md
├─ tools/             开发期脚本：图标生成、抓取探针与诊断（见文末说明）
├─ data/              运行时目录，扫码二维码等文件由服务自动生成，不入库
├─ run.py             命令行入口
├─ 启动校园助手.bat     双击启动
├─ 登录一次.bat        首次登录两个模块
├─ LICENSE            MIT
├─ README.md
└─ 使用说明.txt
```

## 三、快速开始

1. 双击 `启动校园助手.bat`（或命令行 `python run.py serve`）。
2. 控制台会打印：
   - 本机地址：`http://127.0.0.1:8765/`
   - 手机地址（同一 Wi-Fi）：`http://<电脑IP>:8765/`
   - 手机扫码二维码图片路径
3. 首次启动若 Windows 防火墙弹窗，勾选 **“专用网络”** 并允许访问。

## 四、安装到安卓手机（核心用法）

1. 手机和电脑连接 **同一个 Wi-Fi**。
2. 手机浏览器打开控制台打印的 `http://<电脑IP>:8765/`，或用相机扫二维码。
3. 浏览器菜单 → **“添加到主屏幕 / 安装应用”**。
4. 桌面出现「校园助手」图标，点击即以独立全屏 App 打开（PWA）。

> 校园网若开启“设备隔离/访客网络”，手机和电脑互相访问不到；请用普通 Wi-Fi 或手机开热点给电脑连。

## 五、接口说明（给其它程序调用）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/all` | 读两模块缓存并合并（毫秒级） |
| POST | `/api/all` | 真实抓取两模块并合并（约 1~3 分钟） |
| POST | `/api/refresh` | 同 POST `/api/all` |
| GET | `/api/dreamspace` | 只读到梦空间缓存 |
| GET | `/api/xuexitong` | 只读学习通缓存 |
| GET | `/api/health` | 状态 + 局域网地址 |
| GET | `/api/docs` | 接口契约 |

示例：

```bash
curl "http://127.0.0.1:8765/api/all"        # 读缓存
curl -X POST "http://127.0.0.1:8765/api/all" # 真实抓取
```

```python
from campus import fetch_cached, fetch_all, serve
data = fetch_cached()   # 合并后的统一 JSON
```

## 六、命令行

```bash
python run.py serve              # 启动服务（默认）
python run.py fetch --cache      # 读缓存输出合并 JSON
python run.py refresh            # 真实抓取并打印摘要
python run.py show               # 打印摘要
python run.py login --headed     # 单独登录（各模块首次扫码一次）
```

## 七、子模块路径配置

统一后端 **不改动** 两个原程序源码，直接复用它们已保存的登录态与缓存。两个子模块分别来自：

- 到梦空间：[dreamspace-task-module](https://github.com/free666-chu/dreamspace-task-module)（含 `dreamspace/` 包）
- 学习通：[xuexitong-assistant](https://github.com/free666-chu/xuexitong-assistant)（含 `xuexitong/` 包）

把这两个仓库和本仓库放在同一层目录，就能自动找到：

```
<任意目录>/
├─ campus-assistant/        本仓库
├─ dreamspace-task-module/  含 dreamspace/
└─ xuexitong-assistant/     含 xuexitong/
```

放在别处也行，用环境变量指过去：

```powershell
set DREAMSPACE_HOME=D:\tools\dreamspace-task-module
set XUEXITONG_HOME=D:\tools\xuexitong-assistant
```

未设置时按上面的同级目录推导，推导结果可在 `python run.py show` 的输出里核对；也可以直接改 `campus/config.py` 里的 `DEFAULT_DREAMSPACE_HOME` / `DEFAULT_XUEXITONG_HOME`。

## 八、依赖

复用两个原程序的运行环境（Playwright + Edge/Chrome + segno）。图标生成需 Pillow（可选）。若 `python run.py serve` 提示缺依赖，请先保证原程序能正常运行。

## 九、安卓原生 App（APK）

除了 PWA，还在 [android/](android/) 目录提供了**完整的原生安卓工程**（Kotlin + WebView），用 Android Studio 打开即可打包成 `.apk` 安装到手机。详见 [android/README.md](android/README.md)。

（本机未安装 Java/Android SDK，故未直接编译 APK；PWA 已覆盖日常使用场景，原生 App 是给想要桌面图标 + 独立应用体验的场景。）

## 十、多线程提速（并行抓取）

为了减少抓取等待时间，抓取已改为**并行**：

1. **到梦空间 ∥ 学习通**：两个平台在各自独立浏览器里同时抓取（`campus/aggregator.py` 用线程池并行），总耗时 ≈ 两个平台中较慢的那个，而不是两者相加。
2. **学习通逐门课并行**：学习通最慢的部分是“逐门课抓作业考试”，已改为多线程并行（每个线程独立开一个无头浏览器、共享登录 Cookie）。默认 4 线程，可用环境变量调：

   ```bash
   set XXT_COURSE_WORKERS=8   # Windows 命令行；课程多时可加大
   ```

   线程数建议 4~8；过多会同时开多个 Edge 进程、占用内存，收益递减。

改动位置：[campus/aggregator.py](campus/aggregator.py)（两平台并行）、原学习通模块 `xuexitong/collector.py`（逐门课并行，向后兼容：`XXT_COURSE_WORKERS=1` 时回到原来的串行逻辑）。

## 十一、tools/ 下的脚本

`tools/` 是开发期用过的一次性脚本，留档说明抓取思路，**不参与运行时**：

| 脚本 | 作用 |
| --- | --- |
| `make_icons.py` / `make_android_icons.py` | 生成 PWA 图标与安卓启动图标（已生成 `web/icons/*.png`、`android/.../mipmap-*`） |
| `probe_*.py` | 抓取探针：无头浏览器打开某个页面或接口，打印 DOM / 响应结构，用来定位字段所在位置 |
| `diag_*.py` | 只读诊断：检查两个模块的登录 Cookie 是否还在、PWA 页面能否正常渲染 |
| `test_*.py` | 小范围验证：并行抓取、课表解析、正文改写 |
| `run_full_collect.py` | 跑一次完整抓取，把结果写到 `tools/full_collect_result.json` |
| `_paths.py` | 所有脚本共用的路径解析：按环境变量或同级目录定位两个子仓库 |

`tools/full_collect_result.json` 在仓库里是**合成样例**，只保留字段结构（`profile` / `timetable` / `courses` / `tasks`），值全是示例，不含真实账号数据。要看真实结构，跑一次 `python tools/run_full_collect.py` 会用本机抓取结果覆盖它，那份别提交。

