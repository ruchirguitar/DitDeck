#pragma once
#include "InstrumentCore.h"
#include <lvgl.h>

// One render adapter for v8.4 software rendering. Retain the layouts, input
// handlers, and disabled/pressed opacity of the upstream screens. Do not add
// styles to every widget in the small LVGL pool.
namespace InstrumentTheme {
inline bool nativePanel=false;
inline decltype(lv_draw_ctx_t::draw_rect) originalRect=nullptr;
inline decltype(lv_draw_ctx_t::draw_letter) originalLetter=nullptr;
inline lv_color_t background(lv_color_t c,bool large){
  const auto &p=Instrument::colors();
  auto rgb=lv_color_to32(c);
  int r=(rgb>>16)&255,g=(rgb>>8)&255,b=rgb&255;
  if(large)return lv_color_hex(p.bg);
  if(c.full==lv_color_hex(p.accent).full)return c;
  if(c.full==lv_color_hex(p.panel).full||c.full==lv_color_hex(p.well).full||
     c.full==lv_color_hex(p.accept).full||c.full==lv_color_hex(p.danger).full||
     c.full==lv_color_hex(p.strip).full||c.full==lv_color_hex(p.bg).full)return c;
  if(r>g+50&&r>b+35)return lv_color_hex(p.danger);
  if(r>170&&g>115&&b<80)return lv_color_hex(p.strip);
  if(g>r+50&&g>b+25)return lv_color_hex(p.accept);
  if(r+g+b<80)return lv_color_hex(p.well);
  if(g>145&&b>140&&r<170)return lv_color_hex(p.strip);
  if(r>225&&g>225&&b>225)return lv_color_hex(p.well);
  return lv_color_hex(p.panel);
}
inline void rectangle(lv_draw_ctx_t *ctx,const lv_draw_rect_dsc_t *src,const lv_area_t *area){
  if(nativePanel){originalRect(ctx,src,area);return;}
  const auto &p=Instrument::colors();
  auto d=*src;
  bool large=lv_area_get_width(area)>=300&&lv_area_get_height(area)>110;
  d.bg_color=background(d.bg_color,large);
  d.bg_grad.dir=LV_GRAD_DIR_NONE;
  d.shadow_width=0;
  if(d.border_width){
    d.border_color=lv_color_hex(p.faint);
    d.border_opa=LV_OPA_40;
    d.border_width=1;
  }
  d.outline_color=lv_color_hex(p.accent);
  if(d.radius!=LV_RADIUS_CIRCLE && (d.radius||lv_area_get_height(area)>18))
    d.radius=large?0:(lv_coord_t)LV_MIN(p.radius,lv_area_get_height(area)/2);
  originalRect(ctx,&d,area);
}
inline void letter(lv_draw_ctx_t *ctx,const lv_draw_label_dsc_t *src,const lv_point_t *at,uint32_t code){
  if(nativePanel){originalLetter(ctx,src,at,code);return;}
  auto d=*src;
  const auto &p=Instrument::colors();
  auto rgb=lv_color_to32(d.color);
  int r=(rgb>>16)&255,g=(rgb>>8)&255,b=rgb&255;
  if(d.color.full!=lv_color_hex(p.ink).full&&d.color.full!=lv_color_hex(p.accent).full&&
     d.color.full!=lv_color_hex(p.warning).full&&d.color.full!=lv_color_hex(p.faint).full){
    d.color=lv_color_hex(r>g+65?p.warning:(b>r+45||g>r+45||g>b+65)?p.accent:p.ink);
  }
  originalLetter(ctx,&d,at,code);
}
inline void install(lv_disp_drv_t &driver){
  auto *ctx=driver.draw_ctx;
  if(!ctx||ctx->draw_rect==rectangle)return;
  originalRect=ctx->draw_rect;
  originalLetter=ctx->draw_letter;
  ctx->draw_rect=rectangle;
  ctx->draw_letter=letter;
}
}
