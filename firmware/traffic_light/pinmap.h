/*------------------------------------------------------------------------------
 * Pin map of the traffic light controller on the Keil MCBSTM32F400.
 * Must match boards/mcbstm32f400_traffic_light_pinmap.yaml (REQ-TL-08).
 *
 *   Signal            Board part     Port/pin
 *   Car red           LED LD3        PG6
 *   Car amber         LED LD4        PG7
 *   Car green         LED LD5        PG8
 *   Pedestrian red    LED LD6        PH2
 *   Pedestrian green  LED LD7        PH3
 *   Request lamp      LED LD8        PH6
 *   Pedestrian button USER button    PG15 (active low)
 *----------------------------------------------------------------------------*/
#ifndef PINMAP_H
#define PINMAP_H

#include "stm32f4xx_hal.h"
#include "tl_config.h"

typedef struct {
  GPIO_TypeDef *port;
  uint16_t      pin;
} tl_pin_t;

/* Output signals */
#if TL_FAULT == 2
#define PIN_CAR_RED     { GPIOG, GPIO_PIN_7 }
#define PIN_CAR_AMBER   { GPIOG, GPIO_PIN_6 }
#else
#define PIN_CAR_RED     { GPIOG, GPIO_PIN_6 }
#define PIN_CAR_AMBER   { GPIOG, GPIO_PIN_7 }
#endif
#define PIN_CAR_GREEN   { GPIOG, GPIO_PIN_8 }
#define PIN_PED_RED     { GPIOH, GPIO_PIN_2 }
#define PIN_PED_GREEN   { GPIOH, GPIO_PIN_3 }
#define PIN_REQUEST     { GPIOH, GPIO_PIN_6 }

/* Pedestrian push button (USER button, pressed = low) */
#define PED_BUTTON_PORT GPIOG
#if TL_FAULT == 1
#define PED_BUTTON_PIN  GPIO_PIN_14
#else
#define PED_BUTTON_PIN  GPIO_PIN_15
#endif
#define PED_BUTTON_PRESSED GPIO_PIN_RESET

#endif
