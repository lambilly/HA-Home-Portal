#pragma once

#include "esphome/components/i2c/i2c.h"
#include "esphome/components/touchscreen/touchscreen.h"
#include "esphome/core/component.h"
#include "esphome/core/gpio.h"

namespace esphome::st77922_hph {

using namespace touchscreen;

class ST77922Touchscreen : public Touchscreen, public i2c::I2CDevice {
 public:
  void setup() override;
  void dump_config() override;

  void set_reset_pin(GPIOPin *pin) { this->reset_pin_ = pin; }
  void set_interrupt_pin(InternalGPIOPin *pin) { this->interrupt_pin_ = pin; }

 protected:
  void update_touches() override;

  GPIOPin *reset_pin_{nullptr};
  InternalGPIOPin *interrupt_pin_{nullptr};

  // 控制器支持的最大触点数（上电从 0x0009 读出），决定每次要读多少字节把 FIFO 排空
  uint8_t max_points_{1};
  // 连续读失败计数，用于避免日志刷屏
  uint16_t read_fail_count_{0};

  // ---- 幽灵触摸防护（EMI 两帧确认）----
  // 车载环境（热点手机贴屏发射 / 车载电源纹波）会在 I2C 数据上产生单帧毛刺，
  // 旧驱动一帧合格就上报，表现为无人触摸时页面乱切。
  // 策略：未确认前先记候选点，下一帧坐标仍相近才上报；确认后连续报直到抬起。
  bool phantom_pending_valid_{false};   // 有候选点待确认
  int16_t phantom_pending_x_{0};        // 候选点坐标（原生竖屏系）
  int16_t phantom_pending_y_{0};
  bool touch_confirmed_{false};         // 当前触摸已通过两帧确认
  uint16_t phantom_count_{0};           // 被过滤掉的候选数（诊断用）
};

}  // namespace esphome::st77922_hph
