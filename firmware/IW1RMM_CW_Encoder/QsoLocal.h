#pragma once
#include <lvgl.h>

namespace QsoLocal {
lv_obj_t *addButton(lv_obj_t *parent);
bool launch(lv_obj_t *button,const char *contact,const char *band,const char *freq,const char *station,const char *sent=nullptr);
void poll();
bool startPaddle();
void stopPaddle();
bool paddleActive();
unsigned takePaddle();
}
