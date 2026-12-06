/*------------------------------------------------------------------------------
 * VaultTest firmware for the Keil MCBSTM32F400 (STM32F407IG)
 * FYP 1 proof of concept, Kaveetiran A/L Sitambaram, UTM FAI
 *
 * Two features run at the same time (two RTOS threads):
 *   1. Blinker  : LED LD1 blinks, 500 ms on / 500 ms off.
 *                 USER button stops it, pressing again starts it.
 *                 LCD line "LED : RUNNING" or "LED : STOPPED".
 *   2. Joystick : the LCD shows the direction being pushed,
 *                 e.g. "JOY : LEFT". Released shows "JOY : NONE".
 *
 * SEED_BUG = 1 plants a known bug on purpose (LEFT and RIGHT swapped),
 * so we can show that a VaultTest test catches it. Keep it 0 for the
 * correct firmware.
 *----------------------------------------------------------------------------*/

#include "main.h"
#include "GLCD_Config.h"                // Keil.MCBSTM32F400::Board Support:Graphic LCD
#include "Board_GLCD.h"                 // ::Board Support:Graphic LCD
#include "Board_LED.h"                  // ::Board Support:LED
#include "Board_Buttons.h"              // ::Board Support:Buttons
#include "Board_Joystick.h"             // ::Board Support:Joystick

#define SEED_BUG   0                    // 0 = correct firmware, 1 = planted bug
#define FW_VERSION "1.0"

#define KEY_USER   1U                   // USER button bit in Buttons_GetState()

// Main stack size must be multiple of 8 bytes
#define APP_MAIN_STK_SZ (1024U)
uint64_t app_main_stk[APP_MAIN_STK_SZ / 8];
const osThreadAttr_t app_main_attr = {
  .stack_mem  = &app_main_stk[0],
  .stack_size = sizeof(app_main_stk)
};

extern GLCD_FONT GLCD_Font_16x24;

static osMutexId_t  lcd_lock;           // both threads write to the LCD
static osThreadId_t tid_led;
static volatile uint32_t led_running = 1U;

/* Write one 20-character line on the LCD (row 0..9) */
static void lcd_line (uint32_t row, uint32_t fg, const char *text) {
  osMutexAcquire(lcd_lock, osWaitForever);
  GLCD_SetForegroundColor(fg);
  GLCD_DrawString(0U, row * 24U, text);
  osMutexRelease(lcd_lock);
}

/*------------------------------------------------------------------------------
  Thread 1a: blink LED LD1 (500 ms on, 500 ms off) while running
 *----------------------------------------------------------------------------*/
static void led_toggle (void) {
  led_running ^= 1U;
  lcd_line(3U, GLCD_COLOR_BLACK, led_running ? "LED : RUNNING       "
                                             : "LED : STOPPED       ");
}

static __NO_RETURN void thrLED (void *argument) {
  (void)argument;
  for (;;) {
    if (led_running) {
      LED_On(0U);
      if (osThreadFlagsWait(1U, osFlagsWaitAny, 500U) == 1U) { led_toggle(); }
      LED_Off(0U);
      if (led_running &&
          (osThreadFlagsWait(1U, osFlagsWaitAny, 500U) == 1U)) { led_toggle(); }
    } else {
      LED_Off(0U);
      osThreadFlagsWait(1U, osFlagsWaitAny, osWaitForever);  // sleep until USER
      led_toggle();
    }
  }
}

/*------------------------------------------------------------------------------
  Thread 1b: USER button toggles the blinker (on press, not on release)
 *----------------------------------------------------------------------------*/
static __NO_RETURN void thrBUT (void *argument) {
  uint32_t last = 0U, now;
  (void)argument;
  for (;;) {
    now = Buttons_GetState() & KEY_USER;
    if ((now != 0U) && (last == 0U)) {
      osThreadFlagsSet(tid_led, 1U);
    }
    last = now;
    osDelay(50U);
  }
}

/*------------------------------------------------------------------------------
  Thread 2: show the joystick direction on the LCD
 *----------------------------------------------------------------------------*/
static const char *joy_text (uint32_t j) {
  if (j & JOYSTICK_CENTER) { return "JOY : SELECT        "; }
  if (j & JOYSTICK_UP)     { return "JOY : UP            "; }
  if (j & JOYSTICK_DOWN)   { return "JOY : DOWN          "; }
#if SEED_BUG
  if (j & JOYSTICK_LEFT)   { return "JOY : RIGHT         "; }   // planted bug
  if (j & JOYSTICK_RIGHT)  { return "JOY : LEFT          "; }   // planted bug
#else
  if (j & JOYSTICK_LEFT)   { return "JOY : LEFT          "; }
  if (j & JOYSTICK_RIGHT)  { return "JOY : RIGHT         "; }
#endif
  return "JOY : NONE          ";
}

static __NO_RETURN void thrJOY (void *argument) {
  uint32_t last = 0xFFFFFFFFU, now;
  (void)argument;
  for (;;) {
    now = Joystick_GetState();
    if (now != last) {
      lcd_line(5U, (now != 0U) ? GLCD_COLOR_RED : GLCD_COLOR_BLACK, joy_text(now));
      last = now;
    }
    osDelay(20U);                       // checked every 20 ms, well under 200 ms
  }
}

/*------------------------------------------------------------------------------
  Application main thread
 *----------------------------------------------------------------------------*/
__NO_RETURN void app_main (void *argument) {
  (void)argument;

  LED_Initialize();
  Buttons_Initialize();
  Joystick_Initialize();
  GLCD_Initialize();

  lcd_lock = osMutexNew(NULL);

  GLCD_SetBackgroundColor(GLCD_COLOR_WHITE);
  GLCD_ClearScreen();
  GLCD_SetFont(&GLCD_Font_16x24);
  GLCD_SetBackgroundColor(GLCD_COLOR_BLUE);
  GLCD_SetForegroundColor(GLCD_COLOR_WHITE);
  GLCD_DrawString(0U, 0U * 24U, "   VaultTest  FW    ");
#if SEED_BUG
  GLCD_DrawString(0U, 1U * 24U, "  v" FW_VERSION "  BUG BUILD   ");
#else
  GLCD_DrawString(0U, 1U * 24U, "  v" FW_VERSION "  MCBSTM32F400");
#endif
  GLCD_SetBackgroundColor(GLCD_COLOR_WHITE);

  lcd_line(3U, GLCD_COLOR_BLACK, "LED : RUNNING       ");
  lcd_line(5U, GLCD_COLOR_BLACK, "JOY : NONE          ");
  lcd_line(8U, GLCD_COLOR_DARK_GREY, "USER = stop/start   ");
  lcd_line(9U, GLCD_COLOR_DARK_GREY, "Move the joystick   ");

  tid_led = osThreadNew(thrLED, NULL, NULL);
  osThreadNew(thrBUT, NULL, NULL);
  osThreadNew(thrJOY, NULL, NULL);

  osThreadExit();
}
