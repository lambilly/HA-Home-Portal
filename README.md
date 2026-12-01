# HA Home Portal（HPH）

基于 ESPHome + Home Assistant 的 3.5 寸简控屏：一块现成的 LCDWIKI ES3C35P（ESP32-S3 N16R8）开发板，配自定义 ST77922 QSPI 显示/触摸驱动，通过 MQTT 与 Home Assistant 双向联动，把全屋灯光、窗帘、空调、音乐、场景控制装进一块触屏。

> 姊妹项目 **HA Smart Remote（HSR）** 采用自组硬件模块并内置 ASR 语音；本项目则直接使用现成开发板 + 自定义屏幕驱动，通过 HA 侧 TTS 播报实现语音反馈，两条技术路线互为参照。

## 项目亮点

- **现成开发板即可复刻**：无需自制 PCB，LCDWIKI ES3C35P（ESP32-S3 N16R8 / 3.5" 320×480 ST77922 QSPI / 内置 TDDI 触摸）开箱即用
- **自定义 ST77922 驱动组件**：`components/st77922_hph/` 处理 QSPI 四线无 DC 引脚、双软复位防 OTA 黑屏、内置触摸 I2C 0x55 单次突发读 + 30ms 轮询
- **LVGL9 全量 UI 编译进固件**：首页六宫格 + 快捷/灯光/窗帘/空调/音乐/概览二级页 + 家居/网络/系统/通知三级页，状态签名闸门避免整屏重绘卡顿
- **MQTT 数据帧推送**：HA packages 将 38 个状态字段压缩成一帧 JSON（QoS1 + retain，5s 周期），屏端 `on_json_message` 一次解析
- **乐观反馈**：按键即变 UI，不等下一帧数据回传
- **在线监测**：LWT + 45s 心跳判离线，网络/系统页实时展示 IP、RSSI、堆内存、循环耗时
- **TTS 播报**：ES8311 DAC + I2S，HA 侧脚本通过 announcement pipeline 播报通知
- **通知中心**：8 槽环形缓冲，未读逐条标记，支持滚动长文

## 仓库结构

```
├── ha-home-portal.yaml     # ESPHome 主配置（MQTT 骨架、LVGL、音频、心跳）
├── hph-screen-test.yaml    # 阶段一点屏测试固件
├── board/es3c35p.yaml      # 板级配置（换板只改这一处 !include）
├── components/st77922_hph/ # 自定义 ST77922 QSPI 显示+触摸 ESPHome 组件
├── ui_ha_home_portal/                 # LVGL UI 页面（YAML）+ 字体表
├── include/                # C++ 头文件（通知存储、GB2312 字符集）
├── ha/                     # HA packages、脚本、场景、Lovelace 卡片
├── fonts/                  # Noto Sans SC + Material Design Icons
├── _check8.py              # 语法/引用/字表一致性校验脚本
└── secrets.yaml.example    # 密钥模板
```

## 上手

1. **准备密钥**：`cp secrets.yaml.example secrets.yaml`，填入 WiFi / MQTT / API key（ESPHome 在线生成器可产 32 字节 base64）
2. **烧录固件**：ESPHome 编译 `ha-home-portal.yaml`，USB 首刷后走 OTA
3. **部署 HA 侧**：
   - `ha/hph_*.yaml` → HA `/config/packages/`
   - `ha/hph_scripts.yaml` → 合入 `/config/scripts.yaml`（`script: !include scripts.yaml`）
   - `ha/hph_scenes.yaml` → 合入 `/config/scenes.yaml`（`scene: !include scenes.yaml`）
   - 重启 Home Assistant
4. **验证**：屏幕以 `ha-home-portal` 上线，MQTT 根 `esphome/ha-home-portal`（`cmd/` = HA→屏，`state/` = 屏→HA）

## 硬件

| 项 | 型号 |
|----|------|
| 主控 | ESP32-S3 N16R8（16MB Flash / 8MB PSRAM） |
| 屏幕 | 3.5" 320×480 ST77922 QSPI（TDDI 触摸 I2C 0x55） |
| 音频 | ES8311 DAC（I2S），WS2812 指示灯 |
| 电池 | ADC 采样 |

> 板级手册、原理图、引脚表请从 LCDWIKI / 微雪产品页下载（版权原因本仓库不收录）。

## 字体许可

- `NotoSansSC-SemiBold.ttf`：SIL Open Font License 1.1（Google Noto）
- `materialdesignicons-webfont.ttf`：SIL Open Font License 1.1（Templarian Material Design Icons）

## 许可证

MIT — 详见 [LICENSE](LICENSE)
