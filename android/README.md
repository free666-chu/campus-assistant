# 校园助手 · 安卓客户端（原生 APK）

这是一个用 WebView 加载电脑端「校园助手」服务的安卓 App。装上后就是一个**独立的手机应用**：有自己的图标、全屏界面、右上角菜单（刷新 / 回首页 / 设置地址），不再依赖浏览器。

## 一、原理

- 电脑端：运行 [校园助手](../)（`python run.py serve`），在 `0.0.0.0:8765` 提供网页 + 数据接口。
- 手机端：本 App 用 WebView 打开 `http://电脑IP:8765/`，展示学习通 + 到梦空间数据。

## 二、打包成 APK

本机没装 Android SDK，所以这里给出的是**完整 Android 工程源码**，需要用 Android Studio 打包一次：

1. 电脑安装 [Android Studio](https://developer.android.com/studio)（装完自带 SDK + Gradle）。
2. Android Studio 打开本目录 `android/`。
3. 等它同步依赖完成后，菜单 **Build → Build App Bundle(s) / APK(s) → Build APK(s)**。
4. 生成的 APK 在 `android/app/build/outputs/apk/debug/app-debug.apk`，发到手机安装即可。

> 想直接装到手机：手机开「开发者选项 → USB 调试」，数据线连电脑，点 Android Studio 的「Run ▶」按钮即可自动安装。

## 三、首次使用

1. 电脑端先启动「校园助手」（双击 [启动校园助手.bat](../启动校园助手.bat)），看控制台打印的手机地址（如 `http://10.70.212.171:8765/`）。
2. 手机打开本 App，右上角菜单 → **设置地址**，填入那个地址，保存。
3. 之后打开 App 即直达，可点右上角「刷新」更新数据。

> 地址已存手机本地，电脑 IP 变了只需在「设置地址」里改一次。

## 四、工程结构

```
android/
├─ settings.gradle.kts           项目配置
├─ build.gradle.kts              根构建（AGP 8.1.0 + Kotlin 1.9.0）
├─ gradle.properties
└─ app/
   ├─ build.gradle.kts           应用模块（compileSdk 34，minSdk 24）
   ├─ proguard-rules.pro
   └─ src/main/
      ├─ AndroidManifest.xml     权限 + 明文 HTTP + 启动 Activity
      ├─ java/com/campus/assistant/MainActivity.kt   WebView 逻辑
      └─ res/
         ├─ layout/activity_main.xml
         ├─ values/{strings,colors,themes}.xml
         ├─ xml/network_security_config.xml          允许局域网 HTTP
         ├─ mipmap-*/ic_launcher.png                 应用图标
         └─ drawable/ic_launcher_square.png
```

## 五、可选：不用 Android Studio 的命令行打包

若你本机有 JDK 17 + Android SDK，命令行也能打：

```bash
cd android
# 生成 gradle wrapper（首次）
gradle wrapper --gradle-version 8.2
./gradlew assembleDebug   # Windows 用 gradlew.bat
```

产物同样在 `app/build/outputs/apk/debug/app-debug.apk`。
