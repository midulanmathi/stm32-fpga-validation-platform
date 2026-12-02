#include "protocol.h"

uint8_t crc8(const uint8_t *data, uint16_t len)
{
    uint8_t crc = 0;

    for (uint16_t i = 0; i < len; i++) {
        crc ^= data[i];

        for (int bit = 0; bit < 8; bit++) {
            if (crc & 0x80)
                crc = (crc << 1) ^ 0x07;
            else
                crc <<= 1;
        }
    }

    return crc;
}

void encode_packet(uint16_t seq,
                   uint16_t sample,
                   uint8_t packet[PACKET_SIZE])
{
    packet[0] = SYNC_BYTE;
    packet[1] = seq & 0xFF;
    packet[2] = seq >> 8;
    packet[3] = sample & 0xFF;
    packet[4] = sample >> 8;
    packet[5] = crc8(packet, PACKET_SIZE - 1);
}
