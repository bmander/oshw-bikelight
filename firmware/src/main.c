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
#include <util/atomic.h>
#include <util/delay.h>

#define EN      PB0   /* OC0A PWM -> EN */
#define USBSEN  PB1   /* TPS2121 ST */
#define BTN     PB2   /* button, active-low */

/* brightness = PWM duty (0..255) into EN; DIMC averages it to DC LED current */
static const uint8_t LEVELS[] = { 18, 80, 255 };   /* low, med, high (>=~1% min) */
#define NLEV (sizeof(LEVELS) / sizeof(LEVELS[0]))

/* blink patterns: on/off milliseconds. A 0 phase means "stay here" -> STEADY. */
enum { P_STEADY, P_SLOW, P_FAST, P_PULSE, NPAT };
static const uint16_t PAT_ON[]  = { 0, 500, 120,   60 };
static const uint16_t PAT_OFF[] = { 0, 500, 120, 1400 };

/* battery thresholds: 10-bit ADC, 1.1 V ref, 1M/300k divider -> ADC ~ VBAT*214.8
 * 3.4 V ~= 730 (warn), 2.9 V ~= 623 (cut). Protected cell trips a bit lower. */
#define VBAT_WARN 730
#define VBAT_CUT  620

/* UI / housekeeping timing (ms) — the bits most likely to be retuned */
#define HOLD_MS           800   /* press-and-hold to turn off */
#define CLICK_MS          300   /* double-click window */
#define DEBOUNCE_MS        20
#define BATT_MS          1000   /* battery sample interval */
#define STUTTER_PERIOD_MS 5000  /* low-batt warning cadence */
#define STUTTER_BLANK_MS    80  /* low-batt warning blip length */
#define TICK_DIV            4   /* Timer0 overflows (~256 us) per ~1 ms tick */

uint8_t EEMEM ee_level = NLEV - 1;
uint8_t EEMEM ee_pat   = P_STEADY;

/* ~1 ms tick from Timer0 overflow (~3.9 kHz / TICK_DIV) */
volatile uint16_t g_ms;
ISR(TIM0_OVF_vect) { static uint8_t d; if (++d >= TICK_DIV) { d = 0; g_ms++; } }
ISR(PCINT0_vect)   { }   /* button wake — nothing to do */

static uint16_t now(void)
{
    uint16_t t;
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { t = g_ms; }
    return t;
}
#define SINCE(base) ((uint16_t)(t - (base)))   /* wrap-safe elapsed time; uses local `t` */

static void save_settings(uint8_t level, uint8_t pat)
{
    eeprom_update_byte(&ee_level, level);
    eeprom_update_byte(&ee_pat,   pat);
}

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

static void adc_convert(void)
{
    ADCSRA |= (1 << ADSC);
    loop_until_bit_is_clear(ADCSRA, ADSC);
}

/* one VBAT reading on ADC3 against the 1.1 V bandgap (absolute, VSYS-independent) */
static uint16_t read_vbat(void)
{
    ADMUX  = (1 << REFS1) | (1 << MUX1) | (1 << MUX0);     /* 1.1V ref, ADC3 */
    ADCSRA = (1 << ADEN) | (1 << ADPS1) | (1 << ADPS0);    /* enable, /8 */
    adc_convert();                                         /* discard (ref settle) */
    adc_convert();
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
            _delay_ms(DEBOUNCE_MS);
            uint16_t t0 = now();
            press_t = phase_t = batt_t = t0;
            on = 1; consumed = 1; prev = 1; phase_on = 1; low = 0;
            set_sleep_mode(SLEEP_MODE_IDLE);   /* ON: idle between ticks (PWM keeps running) */
            continue;
        }

        uint16_t t = now();
        uint8_t  b = btn_down();

        if (b && !prev) press_t = t;                         /* press edge */
        if (b && !consumed && SINCE(press_t) >= HOLD_MS) {
            on = 0; consumed = 1;                            /* hold -> OFF */
            save_settings(level, pat);
            while (btn_down()) { }
            continue;
        }
        if (!b && prev) {                                    /* release edge */
            if (!consumed) { clicks++; click_t = t; }
            consumed = 0;
        }
        prev = b;

        if (clicks && SINCE(click_t) > CLICK_MS) {           /* resolve clicks */
            if (clicks == 1) { if (++level >= NLEV) level = 0; }  /* short -> brightness */
            else             { if (++pat   >= NPAT) pat   = 0; }  /* double -> pattern */
            clicks = 0;
            save_settings(level, pat);
        }

        if (SINCE(batt_t) >= BATT_MS) {                      /* battery check */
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

        uint16_t dur = phase_on ? PAT_ON[pat] : PAT_OFF[pat];   /* pattern engine */
        if (dur && SINCE(phase_t) >= dur) { phase_on = !phase_on; phase_t = t; }
        uint8_t want = phase_on;
        if (low) {                                           /* low-batt stutter */
            if (SINCE(stutter_t) >= STUTTER_PERIOD_MS) stutter_t = t;
            if (SINCE(stutter_t) < STUTTER_BLANK_MS) want = 0;
        }

        led(want ? LEVELS[eff] : 0);

        sleep_enable(); sleep_cpu(); sleep_disable();        /* idle until next tick */
    }
}
