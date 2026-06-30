/*
 * oshw-bikelight — ATtiny85 firmware
 *
 * One button, flicker-free dimming, blink patterns, and a firmware low-battery
 * warning shown on the main beam. Brightness is a PWM on the TPS61500 EN pin;
 * the driver's DIMC cap filters it to steady DC current (no visible flicker).
 *
 * Pin map (matches hardware/SCHEMATIC.md):
 *   PB0  OC0A  -> TPS61500 EN  (brightness PWM + on/off)
 *   PB1        <- TPS2121 ST   (high = USB/charging, low = on battery)
 *   PB2        <- button to GND (internal pull-up; also PCINT wake)
 *   PB3  ADC3  <- VBAT sense divider (1 M / 300 k)
 *   PB4        spare
 *   PB5        RESET
 *
 * Clock: factory-default 1 MHz (CKDIV8) — no fuse changes needed. Just flash.
 *
 * UI:
 *   from OFF : any press            -> ON at last level
 *   from ON  : short press          -> next brightness (low/med/high)
 *              double-click         -> next pattern (steady/slow/fast/pulse)
 *              hold >= 0.8 s         -> OFF
 *   low batt (battery only): clamp to low + periodic "stutter", then cut off.
 */
#define F_CPU 1000000UL
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <avr/eeprom.h>
#include <util/delay.h>

#define EN      PB0   /* OC0A PWM -> EN */
#define USBSEN  PB1   /* TPS2121 ST */
#define BTN     PB2   /* button, active-low */

/* brightness = PWM duty (0..255) into EN; DIMC averages it to DC LED current */
static const uint8_t LEVELS[] = { 18, 80, 255 };   /* low, med, high (>=~1% min) */
#define NLEV (sizeof(LEVELS) / sizeof(LEVELS[0]))

/* blink patterns: on/off milliseconds (STEADY = always on) */
enum { P_STEADY, P_SLOW, P_FAST, P_PULSE, NPAT };
static const uint16_t PAT_ON[]  = { 0, 500, 120,   60 };
static const uint16_t PAT_OFF[] = { 0, 500, 120, 1400 };

/* battery thresholds: 10-bit ADC, 1.1 V ref, 1M/300k divider -> ADC ~ VBAT*214.8
 * 3.4 V ~= 730 (warn), 2.9 V ~= 623 (cut). Protected cell trips a bit lower. */
#define VBAT_WARN 730
#define VBAT_CUT  620

uint8_t EEMEM ee_level = NLEV - 1;
uint8_t EEMEM ee_pat   = P_STEADY;

/* ~1 ms tick from Timer0 overflow (~3.9 kHz / 4) */
volatile uint16_t g_ms;
ISR(TIM0_OVF_vect) { static uint8_t d; if (++d >= 4) { d = 0; g_ms++; } }
ISR(PCINT0_vect)   { }   /* button wake — nothing to do */

static uint16_t now(void) { uint16_t t; cli(); t = g_ms; sei(); return t; }

/* drive EN: duty 0 holds EN low (driver off); else fast-PWM at `duty` */
static void led(uint8_t duty)
{
    if (duty == 0) {
        TCCR0A = (1 << WGM01) | (1 << WGM00);          /* OC0A disconnected */
        PORTB &= ~(1 << EN);
    } else {
        OCR0A  = duty;
        TCCR0A = (1 << COM0A1) | (1 << WGM01) | (1 << WGM00);
    }
}

/* one VBAT reading on ADC3 against the 1.1 V bandgap (absolute, VSYS-independent) */
static uint16_t read_vbat(void)
{
    ADMUX  = (1 << REFS1) | (1 << MUX1) | (1 << MUX0);     /* 1.1V ref, ADC3 */
    ADCSRA = (1 << ADEN) | (1 << ADPS1) | (1 << ADPS0);    /* enable, /8 */
    ADCSRA |= (1 << ADSC); while (ADCSRA & (1 << ADSC));   /* discard (ref settle) */
    ADCSRA |= (1 << ADSC); while (ADCSRA & (1 << ADSC));
    uint16_t v = ADC;
    ADCSRA = 0;                                            /* ADC off */
    return v;
}

static inline uint8_t usb_present(void) { return (PINB >> USBSEN) & 1; }
static inline uint8_t btn_down(void)    { return !((PINB >> BTN) & 1); }

/* OFF: power-down until the button wakes us */
static void sleep_off(void)
{
    led(0);
    GIMSK |= (1 << PCIE);
    PCMSK |= (1 << PCINT2);                /* PB2 */
    set_sleep_mode(SLEEP_MODE_PWR_DOWN);
    while (!btn_down()) {
        sleep_enable(); sei(); sleep_cpu(); sleep_disable();
    }
    PCMSK &= ~(1 << PCINT2);
}

int main(void)
{
    DDRB  = (1 << EN);                 /* EN output */
    PORTB = (1 << BTN);                /* button pull-up */
    TCCR0B = (1 << CS00);              /* Timer0, no prescale -> ~3.9 kHz PWM */
    TIMSK  = (1 << TOIE0);
    led(0);
    sei();

    uint8_t level = eeprom_read_byte(&ee_level); if (level >= NLEV) level = NLEV - 1;
    uint8_t pat   = eeprom_read_byte(&ee_pat);   if (pat   >= NPAT) pat   = P_STEADY;

    uint8_t  on = 0, prev = 0, consumed = 0, clicks = 0, phase_on = 1, low = 0;
    uint16_t press_t = 0, click_t = 0, phase_t = 0, batt_t = 0, stutter_t = 0;

    for (;;) {
        if (!on) {                          /* OFF: sleep, wake on button -> ON */
            sleep_off();
            _delay_ms(20);                  /* debounce */
            on = 1; consumed = 1; prev = 1; press_t = now();
            phase_on = 1; phase_t = now(); low = 0; batt_t = now();
            continue;
        }

        uint16_t t = now();
        uint8_t  b = btn_down();

        if (b && !prev) press_t = t;                         /* press edge */
        if (b && !consumed && (uint16_t)(t - press_t) >= 800) {
            on = 0; consumed = 1;                            /* hold -> OFF */
            eeprom_update_byte(&ee_level, level);
            eeprom_update_byte(&ee_pat,   pat);
            while (btn_down()) { }
            continue;
        }
        if (!b && prev) {                                    /* release edge */
            if (!consumed) { clicks++; click_t = t; }
            consumed = 0;
        }
        prev = b;

        if (clicks && (uint16_t)(t - click_t) > 300) {       /* resolve clicks */
            if (clicks == 1) level = (level + 1) % NLEV;     /* short -> brightness */
            else             pat   = (pat   + 1) % NPAT;     /* double -> pattern */
            clicks = 0;
            eeprom_update_byte(&ee_level, level);
            eeprom_update_byte(&ee_pat,   pat);
        }

        if ((uint16_t)(t - batt_t) >= 1000) {                /* battery check */
            batt_t = t;
            if (!usb_present()) {
                uint16_t v = read_vbat();
                if (v < VBAT_CUT) { on = 0; continue; }      /* graceful cutoff */
                if (v < VBAT_WARN && !low) { low = 1; stutter_t = t; }
                if (v >= VBAT_WARN) low = 0;
            } else {
                low = 0;
            }
        }

        uint8_t eff = low ? 0 : level;                       /* warn clamps to low */

        uint8_t want;                                        /* pattern engine */
        if (pat == P_STEADY) {
            want = 1;
        } else {
            uint16_t dur = phase_on ? PAT_ON[pat] : PAT_OFF[pat];
            if ((uint16_t)(t - phase_t) >= dur) { phase_on = !phase_on; phase_t = t; }
            want = phase_on;
        }
        if (low) {                                           /* low-batt stutter */
            if ((uint16_t)(t - stutter_t) >= 5000) stutter_t = t;
            if ((uint16_t)(t - stutter_t) < 80) want = 0;
        }

        led(want ? LEVELS[eff] : 0);
    }
}
