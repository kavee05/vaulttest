/*------------------------------------------------------------------------------
 * Pin map of the traffic light controller on the Keil MCBSTM32F400.
 * Must match boards/mcbstm32f400_traffic_light_pinmap.yaml (REQ-TL-08).
 *
 *   Signal            Board part     Port/pin
 *   Car red           LED 0          PH3
 *   Car amber         LED 1          PH6
 *   Car green         LED 2          PH7
 *   Pedestrian red    LED 3          PI10
 *   Pedestrian green  LED 4          PG6
 *   Request lamp      LED 5          PG7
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
#define PIN_CAR_RED     { GPIOH, GPIO_PIN_6 }
#define PIN_CAR_AMBER   { GPIOH, GPIO_PIN_3 }
#else
#define PIN_CAR_RED     { GPIOH, GPIO_PIN_3 }
#define PIN_CAR_AMBER   { GPIOH, GPIO_PIN_6 }
#endif
#define PIN_CAR_GREEN   { GPIOH, GPIO_PIN_7 }
#define PIN_PED_RED     { GPIOI, GPIO_PIN_10 }
#define PIN_PED_GREEN   { GPIOG, GPIO_PIN_6 }
#define PIN_REQUEST     { GPIOG, GPIO_PIN_7 }

/* Pedestrian push button (USER button, pressed = low) */
#define PED_BUTTON_PORT GPIOG
#if TL_FAULT == 1
#define PED_BUTTON_PIN  GPIO_PIN_14
#else
#define PED_BUTTON_PIN  GPIO_PIN_15
#endif
#define PED_BUTTON_PRESSED GPIO_PIN_RESET

#endif
