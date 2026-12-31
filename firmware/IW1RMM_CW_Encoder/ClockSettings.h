#pragma once
#include <lvgl.h>
#include <cstddef>
const char *clockRtcStatus();
namespace ClockSettings {
void open();
void shortTime(char *out,size_t size);
void load();
int offset();
const char *exactOffset(bool plus=false);
void dualTime(char *out,size_t size);
bool setOffsetText(const char *text);
const char *setUtc(const char *text);
void createButton(lv_obj_t *parent);
void formatDisplay(char *out, size_t size);
void refresh();
}
