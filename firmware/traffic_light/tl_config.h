/*------------------------------------------------------------------------------
 * Build selection for the traffic light firmware.
 * This file is rewritten by build_all.py for each build.
 *
 *   TL_FAULT 0 : correct firmware
 *   TL_FAULT 1 : F1 pedestrian button read from the wrong pin
 *   TL_FAULT 2 : F2 car red and car amber LED pins swapped
 *   TL_FAULT 3 : F3 amber phase lasts 1 s instead of 3 s
 *   TL_FAULT 4 : F4 pedestrian green starts while car signal is amber
 *   TL_FAULT 5 : F5 countdown skips one number
 *   TL_FAULT 6 : F6 button accepted during the crossing
 *----------------------------------------------------------------------------*/
#ifndef TL_CONFIG_H
#define TL_CONFIG_H

#define TL_FAULT 0

#endif
