# 保险经纪人助手（insurecrm）

保险经纪人 CRM 工具：客户管理、产品推荐、拜访记录、销售统计、数据备份恢复于一体。

- 应用标识：`com.weapon.insurecrm`
- Dart 包名：`insurecrm`
- Flutter SDK：^3.11.5（Dart ^3.11.5）

## 功能总览

| 模块 | 说明 |
|---|---|
| 登录/注册/找回密码 | 本地账户体系，密码经 `crypto` 哈希存储 |
| 客户管理 | 客户列表、详情、分组、标签（含标签过滤） |
| 产品管理 | 产品列表/详情、产品推荐 |
| 拜访记录 | 日历视图（`table_calendar`）浏览拜访 |
| 地图 | 高德地图客户地图（`amap_flutter_map_plus`）、定位（`geolocator`） |
| OCR 名片识别 | `google_mlkit_text_recognition` 离线识别 |
| 语音输入 | `speech_to_text` 语音转文字、`record` 录音 |
| 统计看板 | `fl_chart` 销售统计图表 |
| 通知中心 | 提醒与消息汇总 |
| 备份/恢复 | ZIP 全量备份（数据库 + 图片目录），支持自动清理旧备份 |

## 🔶 鸿蒙（HarmonyOS / OpenHarmony）适配

> 本分支（`harmonyos`）为鸿蒙适配分支，基于 **Flutter OH 3.50.0+ohos-0.0.1-pre**。
> 主分支仍使用官方 Flutter，请勿混用两个 SDK。环境搭建完整指南参考 `com.weapon.game24` 仓库 harmonyos 分支 README。

### 现状

- `ohos/` 工程已由 `flutter create --platforms ohos .` 生成
- `pubspec.yaml` 的 `dependency_overrides` 已将核心插件替换为 CPF-Flutter 鸿蒙适配版：
  `sqflite`、`path_provider`、`shared_preferences`（全 8 个联邦包）、`permission_handler`、
  `image_picker`、`url_launcher`、`camera`
- **hap 构建成功**：`ohos/entry/build/default/outputs/default/entry-default-unsigned.hap`（约 30MB，未签名）
- **模拟器验证通过**：DevEco 模拟器（HarmonyOS 7.0.0, x86_64）安装运行正常，注册页 UI 渲染完整

### 功能降级说明（无鸿蒙实现，运行时对应功能不可用）

`geolocator` / `amap_flutter_map_plus`（地图定位）、`google_mlkit_text_recognition`（OCR）、
`speech_to_text` / `record`（语音）、`file_picker` / `share_plus`（文件分享）—— 这些插件无 ohos
适配版，Dart 编译与主流程不受影响，仅对应功能页面在鸿蒙上不可用。

### 本项目踩坑记录（在 game24 指南之外补充）

| 问题 | 处理 |
|---|---|
| pub git 缓存 checkout 半截损坏（文件名过长导致） | `git config --global core.longpaths true` 后删除 `%LOCALAPPDATA%\Pub\Cache\git\flutter_packages-*` 重拉 |
| pub 目录扫描报 `Directory listing failed ... errno 3` | pub 缓存路径过深撞 260 字符限制，设 `PUB_CACHE=C:\pc` 缩短路径 |
| sqlite3 native-assets 下载 libsqlite3.a 被墙 | pubspec.yaml 加 `hooks: user_defines: sqlite3: url_pattern:` 经 ghfast.top 代理（已内置） |
| 模拟器安装报 ABI 不匹配（code 9568347） | 模拟器是 x86_64：`flutter build hap --release --target-platform ohos-x64`；真机用默认 ohos-arm64 |
| flutter run / Emulator.exe 常用命令 | `Emulator.exe -start Phone001 -instancePath <deployed目录>`；`hdc install xxx.hap`；`hdc shell aa start -a EntryAbility -b com.weapon.insurecrm` |
| Git Bash 会转义 `/data/...` 设备路径 | hdc 命令用 PowerShell 执行 |

### 构建步骤（环境变量配置见 game24 harmonyos README）

```bash
flutter pub get
flutter build hap --release                          # 真机（arm64）
flutter build hap --release --target-platform ohos-x64   # 模拟器（x64）
```
产物位于 `ohos/entry/build/default/outputs/default/`。模拟器接受未签名包；
`flutter run` 需签名，用 `hdc install <hap>` + `hdc shell aa start -a EntryAbility -b com.weapon.insurecrm` 替代。

## 目录结构

```
lib/
├── main.dart                  # 应用入口
├── database/database_helper.dart  # SQLite（sqflite + FFI，v12）
├── models/                    # customer / product / visit / sale / colleague / tag / user 等
├── pages/                     # 19 个页面（登录、首页、客户、产品、统计、设置等）
├── providers/app_state.dart   # 全局状态（provider）
├── services/backup_service.dart  # 备份/恢复
├── utils/                     # app_logger、image_utils 等
└── widgets/                   # 通用组件
tools/patch_plugins_agp9.py    # AGP 9 插件兼容补丁脚本
```

数据库文件：`insurecrm.db`（v12，表：customers、products、visits、sales、colleagues、reminders、customer_tags、tags、customer_products、customer_relations）

- Windows 桌面端落盘：`C:\Users\<用户>\Documents\insurecrm.db`
- Android 端：应用 Documents 目录
- Web 端：SQLite WASM（`sqflite_common_ffi_web`，shared-worker 模式），数据库文件经 IndexedDB（`sqflite_databases`）持久化，刷新不丢失、支持多标签页共享。依赖 `web/sqlite3.wasm` 与 `web/sqflite_sw.js`（由 `dart run sqflite_common_ffi_web:setup` 生成；GitHub 被墙时 sqlite3.wasm 可经 ghfast.top 等代理下载）。

## 环境要求

- Flutter SDK（含 Windows 桌面支持需 VS C++ 工具链）
- JDK 17（Android Gradle 构建）
- Android SDK：compileSdk 36，minSdk 24
- Gradle 9.5.0 / AGP 9.3.1 / Kotlin 2.4.20

## 国内 Flutter 开发环境配置（完整指南）

本项目的实测环境：Flutter **3.x（Dart ^3.11.5）**、OpenJDK **17 (Temurin)**、Android Studio + Android SDK。以下为国内网络下的完整搭建步骤。

### 1. 核心镜像环境变量（全局，必须最先配置）

Flutter 有两处资源需要走国内镜像：**SDK/Engine 二进制**（`FLUTTER_STORAGE_BASE_URL`）和 **Pub 包**（`PUB_HOSTED_URL`）。

| 变量 | 推荐值 | 说明 |
|---|---|---|
| `FLUTTER_STORAGE_BASE_URL` | `https://storage.flutter-io.cn` | Dart SDK、Engine 产物下载源 |
| `PUB_HOSTED_URL` | `https://pub.flutter-io.cn` | `flutter pub get` 依赖源 |

> **不要使用 `https://mirrors.tuna.tsinghua.edu.cn/flutter`**。
> 该镜像不提供新版 Flutter 的 `dart-sdk-windows-x64.zip`（返回 404），会导致 Dart SDK 下载卡死 / BITS 传输反复重试。
> 国内官方镜像 `storage.flutter-io.cn` 与 `pub.flutter-io.cn` 稳定可用。

**Windows 全局配置（用户级，永久生效）：**

```powershell
# PowerShell — 用户级全局变量，无需管理员权限
[Environment]::SetEnvironmentVariable('FLUTTER_STORAGE_BASE_URL', 'https://storage.flutter-io.cn', 'User')
[Environment]::SetEnvironmentVariable('PUB_HOSTED_URL', 'https://pub.flutter-io.cn', 'User')
[Environment]::SetEnvironmentVariable('ANDROID_HOME', 'C:\Users\<你的用户名>\AppData\Local\Android\Sdk', 'User')
[Environment]::SetEnvironmentVariable('ANDROID_SDK_ROOT', 'C:\Users\<你的用户名>\AppData\Local\Android\Sdk', 'User')
```

> **配置后必须重启终端 / IDE（Android Studio、VS Code）**，否则已运行的进程仍读取旧值。
> 验证：`echo %FLUTTER_STORAGE_BASE_URL%`（CMD）或 `$env:FLUTTER_STORAGE_BASE_URL`（PowerShell）。

**macOS / Linux（写入 `~/.zshrc` 或 `~/.bashrc`）：**

```bash
export FLUTTER_STORAGE_BASE_URL=https://storage.flutter-io.cn
export PUB_HOSTED_URL=https://pub.flutter-io.cn
export ANDROID_HOME=$HOME/Android/Sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools
# 应用：source ~/.zshrc
```

### 2. 安装 Flutter SDK

```bash
# 方式一：git 克隆稳定版（推荐，便于切换版本）
git clone https://github.com/flutter/flutter.git -b stable C:\src\flutter

# 方式二：下载官方压缩包并解压到 C:\src\flutter
# https://docs.flutter.dev/release/archive
```

把 `C:\src\flutter\bin` 加入全局 `PATH`（同样需重启终端）：

```powershell
$path = [Environment]::GetEnvironmentVariable('PATH', 'User')
[Environment]::SetEnvironmentVariable('PATH', "$path;C:\src\flutter\bin", 'User')
```

验证安装（首次运行会自动下载 Dart SDK 与 Engine 产物，走上面配置的镜像）：

```bash
flutter --version
flutter doctor -v
```

### 3. 安装 JDK 17

本项目要求 **Java 17**（Gradle 9.5 + AGP 9 兼容版本）。使用 Eclipse Temurin 17：

- 下载：https://adoptium.net/ （Windows x64 MSI）
- 全局设置 `JAVA_HOME`（通常 installer 自动配置）：

```powershell
[Environment]::SetEnvironmentVariable('JAVA_HOME', 'C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot', 'Machine')
```

验证：`java -version` 应显示 `openjdk version "17.x"`。

> **Android Studio 自带的 JBR 可能是更高版本（如 Java 25），与本项目 Gradle 9.5 不兼容**。
> 即使全局 `JAVA_HOME` 指向 17，Flutter 仍可能优先使用 Android Studio 的 JBR，需显式固定：
>
> ```bash
> flutter config --jdk-dir="C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot"
> ```

> **不要改用 JDK 21"顺便解决" lint 崩溃**：本项目已通过 `android/app/build.gradle` 禁用 release lint 绕过
> （CommentDetector 在 JDK 17 下解析 camera_android 源码崩溃）。JDK 21 是否可用未经过本项目验证。

### 4. 安装 Android Studio 与 Android SDK

1. 安装 Android Studio（自带 SDK，可在 `Settings > SDK Manager` 中管理组件）。
2. 确认 SDK 组件齐全（本项目所需）：
   - `Platform Tools`（adb）
   - `Android SDK Platform 36`（本项目 `compileSdk 36`，更高版本向下兼容）
   - `SDK Build-Tools 36.0.0`
   - `NDK 28.x` —— 构建 APK 必需（版本由 `flutter.ndkVersion` 决定）
   - `cmdline-tools (latest)` —— 提供 `sdkmanager`，`flutter doctor` 必需

   命令行安装：

   ```bash
   sdkmanager "platforms;android-36" "build-tools;36.0.0" "cmdline-tools;latest"
   ```

3. 接受 SDK 许可协议：

   ```bash
   flutter doctor --android-licenses
   ```

### 5. 项目内已内置的镜像（无需再配）

| 位置 | 配置 |
|---|---|
| Gradle 发行版 | `android/gradle/wrapper/gradle-wrapper.properties` → 腾讯镜像 `mirrors.cloud.tencent.com/gradle` |
| Maven 仓库 | `android/build.gradle`、`android/settings.gradle` → 阿里云镜像（`maven.aliyun.com`，已排在 `google()`/`mavenCentral()` 之前） |
| Flutter 引擎 artifacts | `android/build.gradle` 中 `storage.googleapis.com/download.flutter.io` 排在阿里云之后兜底 |

> 已知限制：`storage.googleapis.com/download.flutter.io` 没有国内镜像。debug 变体首次构建若缓存中
> 缺少 `io.flutter:flutter_embedding_debug` 等 artifact，会尝试直连该地址并可能长时间卡住；
> 解决办法是保证 `FLUTTER_STORAGE_BASE_URL` 指向 `storage.flutter-io.cn`（Flutter 工具链会用它替代同域下载），
> 或先在有网络条件的网络完成一次 debug 构建以填充 `~/.gradle/caches`。

### 6. 验证环境

```bash
flutter doctor -v
```

### 7. 常见问题速查

| 现象 | 原因 | 处理 |
|---|---|---|
| `pub get` 超时 | 未配置 Pub 镜像 | 设置 `PUB_HOSTED_URL=https://pub.flutter-io.cn` |
| Gradle 依赖下载卡死（连 Google IP） | 走了 `google()`/`googleapis` 兜底仓库 | 确认阿里云镜像顺序在前；等待超时回退或先在有条件网络构建一次 |
| 环境变量改了不生效 | 进程未重启 | 重启终端 / IDE |
| Gradle 报 Java/Gradle 不兼容 | Flutter 用了 Android Studio 的 JBR | `flutter config --jdk-dir=<JDK 17 路径>` |
| Release 构建报 `lintVitalAnalyzeRelease` + `NoSuchMethodError: List.removeLast()` | lint 的 CommentDetector 在 JDK 17 下崩溃 | 已在 `android/app/build.gradle` 禁用（`checkReleaseBuilds false`），无需处理 |
| 旧版插件报 namespace 缺失 | AGP 9 要求显式 namespace | 已由 `android/build.gradle` 的 `configureAndroidCompat` 自动补齐 |

> **本项目 Android 工具链版本**：
>
> | 组件 | 版本 |
> |---|---|
> | Gradle | `9.5.0`（腾讯镜像分发） |
> | AGP | `9.3.1` |
> | Kotlin (内置 Kotlin) | `2.4.20`，`android.builtInKotlin=true` |
> | Java | 17 |
>
> 配置位置：`android/gradle/wrapper/gradle-wrapper.properties`（Gradle）、
> `android/settings.gradle`（AGP/Kotlin）、`android/gradle.properties`（AGP 9 内置 Kotlin 开关）。

## 构建与运行

```bash
flutter pub get
flutter analyze                  # 代码检查
flutter test                     # 单元测试
flutter run -d windows           # Windows 桌面调试运行
flutter build apk                # Android Release APK
# 产物：build/app/outputs/flutter-apk/app-release.apk
flutter build windows            # Windows Release
```

### Android 已知配置

- `android/app/build.gradle` 中已禁用 release lint（`lint { checkReleaseBuilds false }`）：lint 的 CommentDetector 在 JDK 17 下解析 camera_android 源码会崩溃（`List.removeLast()` 需 JDK 21）。彻底解决可改用 JDK 21 构建。
- AGP 9 启用内置 Kotlin（`android.builtInKotlin=true`），旧版插件（amap_flutter_map_plus 等）缺少 namespace 时由 `android/build.gradle` 的 `configureAndroidCompat` 自动补齐。

## 高德地图 Key 配置

Android 端通过 MethodChannel `com.weapon.insurecrm/maps_config` 读取：
应用内"设置"页保存 `amap_api_key`（SharedPreferences），`MainActivity.kt` 启动时执行高德隐私合规 API 并把 key 提供给地图插件。

## 数据备份

- 备份内容：`insurecrm.db` + 图片等资源目录，打包为 ZIP
- 恢复时先关闭数据库再解压，并做 Zip Slip 路径校验
- 自动清理超过上限的旧备份

> 注：本版本为全新迁移版本，应用标识已从旧包名更名而来，不保证覆盖升级旧版本数据；新装设备首次启动会自动建库。
