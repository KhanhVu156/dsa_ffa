// ATmega328P registers without the Arduino library: Timer1 interrupt, ADC and USART.
#include <avr/interrupt.h>
#include <avr/io.h>
#include <avr/sleep.h>
#include <stdio.h>

static volatile uint8_t seconds, tick;

ISR(TIMER1_COMPA_vect) {                           // every 250 ms
    PORTB ^= 1 << PB5;                             // digital pin 13
    if (++tick == 4) { tick = 0; seconds++; }
}

static int put(char c, FILE *stream) {
    while (!(UCSR0A & 1 << UDRE0)) {}
    UDR0 = c;
    return 0;
}

static uint16_t adc(uint8_t channel) {
    ADMUX = 1 << REFS0 | channel;                  // reference: AVCC
    ADCSRA |= 1 << ADSC;
    while (ADCSRA & 1 << ADSC) {}
    return ADC;
}

int main(void) {
    static FILE serial = FDEV_SETUP_STREAM(put, NULL, _FDEV_SETUP_WRITE);
    stdout = &serial;

    DDRB = 1 << PB5;
    UBRR0 = F_CPU / 8 / 115200 - 1;                // double speed mode
    UCSR0A = 1 << U2X0;
    UCSR0B = 1 << TXEN0;
    ADCSRA = 1 << ADEN | 7;                        // ADC clock 16 MHz / 128 = 125 kHz

    TCCR1B = 1 << WGM12 | 1 << CS12;               // CTC mode, clock / 256 = 62.5 kHz
    OCR1A = 15625 - 1;                             // 62500 * 0.25 s
    TIMSK1 = 1 << OCIE1A;
    sei();

    for (uint8_t shown = 255;;) {
        if (seconds != shown) {
            shown = seconds;
            printf("%u s, A0 = %u\r\n", shown, adc(0));
        }
        sleep_mode();
    }
}
