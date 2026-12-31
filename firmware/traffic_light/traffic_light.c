/*------------------------------------------------------------------------------
 * Pedestrian crossing traffic light controller
 * Keil MCBSTM32F400 (STM32F407IG), CMSIS-RTX5
 * VaultTest FYP 1 case study, Kaveetiran A/L Sitambaram, UTM FAI
 *
 * States (Table 4.2 of the report):
 *   S0 CAR_GO     car green, ped red, LCD "WAIT"   until button, then 2 s
 *   S1 CAR_AMBER  car amber, ped red               3 s
 *   S2 ALL_RED    car red,   ped red               1 s
 *   S3 WALK       car red,   ped green, countdown  10..0, 1 s per step (11 s)
 *   S4 CLEARANCE  car red,   ped red               1 s, then S0
 *
 * The request lamp lights when a button press is accepted in S0 and goes
 * off when the walk phase starts. Presses in S1..S4 are ignored.
 *
 * At reset the controller runs a lamp test: LED 0..7 light one after the
 * other for 300 ms each, so the camera analyser can find each LED.
 *
 * Faults are selected in tl_config.h (TL_FAULT). Each fault changes the
 * code in exactly one place, marked "FAULT Fn".
 *----------------------------------------------------------------------------*/

#include <stdio.h>
#include "main.h"
#include "tl_config.h"
#include "pinmap.h"
#include "Board_GLCD.h"
#include "GLCD_Config.h"
#include "Board_LED.h"

#define FW_VERSION      "2.0"

/* Phase durations in ms */
#define T_REQUEST_MS    2000U           /* button to amber, REQ-TL-02       */
#if TL_FAULT == 3
#define T_AMBER_MS      1000U           /* FAULT F3: amber too short        */
#else
#define T_AMBER_MS      3000U           /* REQ-TL-03                         */
#endif
#define T_ALLRED_MS     1000U           /* REQ-TL-04                         */
#define T_STEP_MS       1000U           /* countdown step, REQ-TL-05         */
#define COUNT_START     10              /* countdown 10 .. 0                 */
#define T_CLEAR_MS      1000U           /* REQ-TL-06                         */

typedef enum { S0_CAR_GO, S1_CAR_AMBER, S2_ALL_RED, S3_WALK, S4_CLEARANCE } tl_state_t;

static const tl_pin_t pin_car_red   = PIN_CAR_RED;
static const tl_pin_t pin_car_amber = PIN_CAR_AMBER;
static const tl_pin_t pin_car_green = PIN_CAR_GREEN;
static const tl_pin_t pin_ped_red   = PIN_PED_RED;
static const tl_pin_t pin_ped_green = PIN_PED_GREEN;
static const tl_pin_t pin_request   = PIN_REQUEST;

/* Main stack size must be a multiple of 8 bytes */
#define APP_MAIN_STK_SZ (1024U)
uint64_t app_main_stk[APP_MAIN_STK_SZ / 8];
const osThreadAttr_t app_main_attr = {
  .stack_mem  = &app_main_stk[0],
  .stack_size = sizeof(app_main_stk)
};

extern GLCD_FONT GLCD_Font_16x24;

static volatile tl_state_t state = S0_CAR_GO;
static osThreadId_t tid_ctrl;
#define FLAG_BUTTON 1U

/*------------------------------------------------------------------------------
  Outputs
 *----------------------------------------------------------------------------*/
static void out (const tl_pin_t *p, uint32_t on) {
  HAL_GPIO_WritePin(p->port, p->pin, on ? GPIO_PIN_SET : GPIO_PIN_RESET);
}

static void lamp (uint32_t x, uint32_t y, uint32_t colour, uint32_t on) {
  GLCD_SetForegroundColor(on ? colour : GLCD_COLOR_DARK_GREY);
  GLCD_DrawBargraph(x, y, 40U, 30U, 100U);
}

/* Car lamps on the left, pedestrian lamps on the right of the LCD */
static void signals (uint32_t car_r, uint32_t car_a, uint32_t car_g,
                     uint32_t ped_r, uint32_t ped_g) {
  out(&pin_car_red,   car_r);
  out(&pin_car_amber, car_a);
  out(&pin_car_green, car_g);
  out(&pin_ped_red,   ped_r);
  out(&pin_ped_green, ped_g);
  lamp( 40U,  52U, GLCD_COLOR_RED,    car_r);
  lamp( 40U,  88U, GLCD_COLOR_YELLOW, car_a);
  lamp( 40U, 124U, GLCD_COLOR_GREEN,  car_g);
  lamp(240U,  70U, GLCD_COLOR_RED,    ped_r);
  lamp(240U, 106U, GLCD_COLOR_GREEN,  ped_g);
}

static void lcd_text (const char *s) {
  GLCD_SetForegroundColor(GLCD_COLOR_BLACK);
  GLCD_DrawString(0U, 8U * 24U, s);
}

static void lcd_count (int n) {
  char buf[24];
  GLCD_SetForegroundColor(GLCD_COLOR_BLACK);
  snprintf(buf, sizeof(buf), "WALK      %2d        ", n);
  GLCD_DrawString(0U, 8U * 24U, buf);
}

/*------------------------------------------------------------------------------
  Button thread: reads the pedestrian button every 20 ms, debounced
 *----------------------------------------------------------------------------*/
static void button_init (void) {
  GPIO_InitTypeDef g = {0};
  __HAL_RCC_GPIOG_CLK_ENABLE();
  g.Pin   = PED_BUTTON_PIN;
  g.Mode  = GPIO_MODE_INPUT;
  g.Pull  = GPIO_PULLUP;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(PED_BUTTON_PORT, &g);
}

static __NO_RETURN void thrButton (void *argument) {
  uint32_t last = 0U, now, stable = 0U;
  (void)argument;
  for (;;) {
    now = (HAL_GPIO_ReadPin(PED_BUTTON_PORT, PED_BUTTON_PIN) == PED_BUTTON_PRESSED) ? 1U : 0U;
    stable = (now == last) ? stable + 1U : 0U;
    if ((now == 1U) && (stable == 2U)) {          /* pressed for 40 ms      */
#if TL_FAULT == 6
      osThreadFlagsSet(tid_ctrl, FLAG_BUTTON);    /* FAULT F6: no state check */
      out(&pin_request, 1U);
#else
      if (state == S0_CAR_GO) {                   /* REQ-TL-07              */
        osThreadFlagsSet(tid_ctrl, FLAG_BUTTON);
        out(&pin_request, 1U);
      }
#endif
    }
    last = now;
    osDelay(20U);
  }
}

/*------------------------------------------------------------------------------
  Controller thread: the state machine
 *----------------------------------------------------------------------------*/
static __NO_RETURN void thrControl (void *argument) {
  int n;
  (void)argument;
  for (;;) {
    /* S0: car go, wait for a request */
    state = S0_CAR_GO;
    signals(0U, 0U, 1U, 1U, 0U);
    lcd_text("WAIT                ");
    osThreadFlagsClear(FLAG_BUTTON);
    osThreadFlagsWait(FLAG_BUTTON, osFlagsWaitAny, osWaitForever);
    osDelay(T_REQUEST_MS);

    /* S1: car amber */
    state = S1_CAR_AMBER;
#if TL_FAULT == 4
    signals(0U, 1U, 0U, 0U, 1U);                  /* FAULT F4: walk during amber */
#else
    signals(0U, 1U, 0U, 1U, 0U);
#endif
    osDelay(T_AMBER_MS);

    /* S2: all red */
    state = S2_ALL_RED;
    signals(1U, 0U, 0U, 1U, 0U);
    osDelay(T_ALLRED_MS);

    /* S3: walk with countdown */
    state = S3_WALK;
    out(&pin_request, 0U);
    signals(1U, 0U, 0U, 0U, 1U);
    for (n = COUNT_START; n >= 0; n--) {
      lcd_count(n);
      osDelay(T_STEP_MS);
#if TL_FAULT == 5
      if (n == 5) { n--; }                        /* FAULT F5: skips 4      */
#endif
    }

    /* S4: clearance */
    state = S4_CLEARANCE;
    signals(1U, 0U, 0U, 1U, 0U);
    lcd_text("WAIT                ");
    osDelay(T_CLEAR_MS);
  }
}

/*------------------------------------------------------------------------------
  Lamp test: each board LED in turn, 300 ms, then all off
 *----------------------------------------------------------------------------*/
static void lamp_test (void) {
  uint32_t i, n = LED_GetCount();
  for (i = 0U; i < n; i++) {
    LED_On(i);
    osDelay(300U);
    LED_Off(i);
    osDelay(100U);
  }
  osDelay(700U);
}

static const char *build_name (void) {
  switch (TL_FAULT) {
    case 1:  return " BUILD F1 BUTTON PIN";
    case 2:  return " BUILD F2 LED SWAP  ";
    case 3:  return " BUILD F3 AMBER 1 S ";
    case 4:  return " BUILD F4 WALK+AMBER";
    case 5:  return " BUILD F5 COUNT SKIP";
    case 6:  return " BUILD F6 BTN IN WLK";
    default: return " BUILD CORRECT      ";
  }
}

/*------------------------------------------------------------------------------
  Application main thread
 *----------------------------------------------------------------------------*/
__NO_RETURN void app_main (void *argument) {
  (void)argument;

  LED_Initialize();
  button_init();
  GLCD_Initialize();

  GLCD_SetBackgroundColor(GLCD_COLOR_WHITE);
  GLCD_ClearScreen();
  GLCD_SetFont(&GLCD_Font_16x24);
  GLCD_SetBackgroundColor(GLCD_COLOR_BLUE);
  GLCD_SetForegroundColor(GLCD_COLOR_WHITE);
  GLCD_DrawString(0U, 0U, " VaultTest TL  v" FW_VERSION " ");
  GLCD_DrawString(0U, 24U, build_name());
  GLCD_SetBackgroundColor(GLCD_COLOR_WHITE);
  GLCD_SetForegroundColor(GLCD_COLOR_BLACK);
  GLCD_DrawString(0U, 7U * 24U, "CAR         WALKER  ");
  GLCD_DrawString(0U, 9U * 24U, "USER = cross request");

  lamp_test();

  tid_ctrl = osThreadNew(thrControl, NULL, NULL);
  osThreadNew(thrButton, NULL, NULL);

  osThreadExit();
}
