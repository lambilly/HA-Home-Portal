> ## ⚠️ 本仓库已归档（Archived）
>
> **硬件与后续开发已整体转移到 [HA-Mobile-Panel](https://github.com/lambilly/HA-Mobile-Panel)，固件升级到 v2.0.0**（480×320 横屏 · ESPHome 2026.12 + LVGL 9，同一块 ES3C35P 开发板）。
> 本仓库仅保留 **1.0 版**历史资料供查阅，不再更新；板级硬件资料（硬件清单 / 引脚 /  ST77922 驱动）请到新仓库获取：`ha_mobile_panel/board/board_hmp.yaml`、`ha_mobile_panel/components/st77922_hmp/`。
>
> **This repository is archived.** Hardware and all further development moved to **[HA-Mobile-Panel](https://github.com/lambilly/HA-Mobile-Panel)** (firmware v2.0.0). This repo keeps the 1.0 history for reference only.

<div align="center">

# HA Home Portal

**基于 ESPHome + Home Assistant 的 3.5" 全屋简控触屏**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: ESP32-S3](https://img.shields.io/badge/Platform-ESP32--S3-red.svg)](https://www.espressif.com/en/products/socs/esp32-s3)
[![Framework: ESPHome](https://img.shields.io/badge/Framework-ESPHome%202026.11-31A8DC.svg)](https://esphome.io)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Enabled-41BDF5.svg)](https://www.home-assistant.io)

把全屋灯光、窗帘、空调、音乐与场景控制装进一块触屏 —— 开箱即用的开发板，无需自制 PCB。

</div>

---

## 项目简介

> 📌 **硬件去向**：本项目使用的 ES3C35P 开发板及配套硬件资料已随固件 2.0.0 一起转入 **[HA-Mobile-Panel](https://github.com/lambilly/HA-Mobile-Panel)**；本仓库（1.0）中的硬件清单与 `board/es3c35p.yaml` 仍是同一块板子的参考。

HA Home Portal（简称 **HPH**）是针对微雪 3.5 寸 ESP32-S3 触控屏开发板（LCDWIKI ES3C35P）开发、运行 ESPHome 的 3.5 寸触控面板，通过 MQTT 与 Home Assistant 双向联动。整套系统由三部分组成：

```
┌──────────────────────┐   MQTT (QoS1)   ┌──────────────────────┐
│   Home Assistant     │ ──────────────► │   HA Home Portal     │
│  packages 状态聚合    │  cmd/* (下行)    │  ESP32-S3 + LVGL9    │
│  scripts / TTS 播报   │ ◄────────────── │  ST77922 QSPI 触屏    │
└──────────────────────┘  state/* (上行)  └──────────────────────┘
```

- **屏端固件**：ESPHome 2026.11 + LVGL9，全部 UI 编译进固件，一次烧录即完整可用
- **HA 侧集成**：一组 packages 负责状态采集与推送、控制桥接、通知下发与在线监测
- **自定义驱动组件**：针对 ST77922 QSPI 屏（无 DC 引脚）与内置 TDDI 触摸的 ESPHome 组件

> 姊妹项目 **[HA Smart Remote（HSR）](https://github.com/lambilly)** 采用自组硬件模块并内置离线 ASR 语音；本项目则直接使用现成开发板 + 自定义屏幕驱动，通过 HA 侧 TTS 播报实现语音反馈。两条技术路线互为参照，可按需选型。

## 项目亮点

| 特性 | 说明 |
|------|------|
| 🔌 **现成开发板即可复刻** | LCDWIKI ES3C35P（ESP32-S3 N16R8 / 3.5" ST77922 QSPI / 内置触摸）开箱即用，无需自制 PCB |
| 🖥️ **自定义 ST77922 驱动组件** | QSPI 四线无 DC 引脚、双软复位防 OTA 黑屏、触摸 I2C 单次突发读 + 30ms 轮询 |
| 🎨 **LVGL9 全量 UI 编译进固件** | 首页六宫格 + 快捷/灯光/窗帘/空调/音乐/概览二级页 + 家居/网络/系统/通知三级页 |
| 📦 **MQTT 数据帧推送** | HA packages 将 38 个状态字段压缩为一帧 JSON（QoS1 + retain，5s 周期），屏端一次解析 |
| ⚡ **乐观反馈** | 按键即变 UI，不等下一帧数据回传，交互零延迟感 |
| 🛡️ **状态签名闸门** | 周期刷新前比对状态签名，避免整屏重绘导致的卡顿 |
| 📡 **在线监测** | LWT + 45s 心跳判离线；网络/系统页实时展示 IP、RSSI、堆内存、循环耗时 |
| 🔊 **TTS 播报** | ES8311 DAC + I2S，HA 侧通过 announcement pipeline 播报通知 |
| 🔔 **通知中心** | 8 槽环形缓冲，进页/翻页逐条标记已读，支持滚动长文 |

## 界面结构

```
首页（2×3 六宫格）
├── 快捷  → 四大常用场景
├── 灯光  → 分房间开关与亮度
├── 窗帘  → 分房间开合与行程
├── 空调  → 开关、模式、温度
├── 音乐  → 播放控制与音量
└── 概览  → 家居 / 网络 / 系统 / 通知 三级页
```

各页面通过主题色区分：快捷黄 · 灯光橙 · 窗帘紫 · 空调蓝 · 音乐粉 · 概览绿。

## 仓库结构

```
├── ha-home-portal.yaml      # ESPHome 主配置（MQTT 骨架、LVGL、音频、心跳）
├── hph-screen-test.yaml     # 阶段一点屏测试固件
├── board/
│   └── es3c35p.yaml         # 板级配置（换板只改这一处 !include）
├── components/
│   └── st77922_hph/         # 自定义 ST77922 QSPI 显示 + 触摸 ESPHome 组件
├── ui_ha_home_portal/       # LVGL UI 页面（YAML）+ 字体表
├── include/                 # C++ 头文件（通知环形缓冲、字符集处理）
├── ha/                      # HA packages、脚本、场景、Lovelace 控制卡片
├── fonts/                   # Noto Sans SC + Material Design Icons
├── _check8.py               # 语法/引用/字表一致性校验脚本
├── secrets.yaml.example     # 密钥模板
├── LICENSE                  # MIT
└── README.md
```

## 快速开始

### 1. 准备密钥

```bash
cp secrets.yaml.example secrets.yaml
```

填入 WiFi / MQTT / API key（ESPHome 在线生成器可产 32 字节 base64 密钥）。

### 2. 烧录固件

1. 在 ESPHome 中打开 `ha-home-portal.yaml`
2. USB 连接首次烧录，之后走 OTA 无线更新
3. 屏幕将以设备名 `ha-home-portal` 上线

### 3. 部署 HA 侧

| 文件 | 部署位置 |
|------|----------|
| `ha/hph_*.yaml` | HA `/config/packages/` |
| `ha/hph_scripts.yaml` | 合入 `/config/scripts.yaml` |
| `ha/hph_scenes.yaml` | 合入 `/config/scenes.yaml` |
| `ha/lovelace_hph_control_card.yaml` | 导入仪表盘（可选，网页端控制） |

部署后重启 Home Assistant。

### 4. 验证

- 屏幕上线后，MQTT 根主题为 `esphome/ha-home-portal`
- HA 侧出现设备 **HA Home Portal**（传感器/控制实体）与 **HA Home Portal MQTT**（MQTT 桥接实体）

## MQTT 主题约定

根主题：`esphome/ha-home-portal`，方向由路径语义区分：

| 主题 | 方向 | 说明 |
|------|------|------|
| `cmd/frame` | HA → 屏 | 38 字段状态帧，QoS1 + retain，5s 周期 |
| `cmd/notify` | HA → 屏 | 通知推送（不 retain） |
| `cmd/light` `cmd/bright` `cmd/sleep` `cmd/autosleep` `cmd/wake` | HA → 屏 | 控制命令（retain） |
| `state/status` | 屏 → HA | 设备状态（retain） |
| `state/heartbeat` | 屏 → HA | 45s 心跳，恒为 `1`，超时判离线 |
| `state/set` | 屏 → HA | 屏端控制回传 `{entity, service, data}` |
| `state/logs` | 屏 → HA | 运行日志 |

## 硬件清单

| 项 | 型号 |
|----|------|
| 主控 | ESP32-S3 N16R8（16MB Flash / 8MB PSRAM） |
| 屏幕 | 3.5" 320×480 ST77922 QSPI（TDDI 触摸，I2C 0x55） |
| 音频 | ES8311 DAC（I2S） |
| 其他 | WS2812 指示灯、电池 ADC 采样 |

> 板级手册、原理图、引脚表请从 LCDWIKI / 微雪产品页下载（版权原因本仓库不收录）。
>
> ⚠️ **本仓库已归档**：该硬件现由 [HA-Mobile-Panel](https://github.com/lambilly/HA-Mobile-Panel)（固件 v2.0.0）继续开发，最新板级配置见其 `ha_mobile_panel/board/board_hmp.yaml`。

## 开发与校验

修改 YAML 后可运行内置校验脚本，检查语法、重复键、include 引用与图标字表一致性：

```bash
python _check8.py
```

> ⚠️ 注意：LVGL UI 全部编译进固件，修改 `ui_ha_home_portal/` 下的 YAML 后需重新编译并 OTA 烧录才能生效。

## 致谢

- [ESPHome](https://esphome.io) · [Home Assistant](https://www.home-assistant.io) · [LVGL](https://lvgl.io)
- [Noto Sans SC](https://fonts.google.com/noto) · [Material Design Icons](https://materialdesignicons.com)（均遵循 SIL Open Font License 1.1）

## 许可证

本项目以 [MIT](LICENSE) 协议开源。
