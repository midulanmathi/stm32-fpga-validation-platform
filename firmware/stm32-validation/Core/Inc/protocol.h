#ifndef PROTOCOL_H
#define PROTOCOL_H

#include <stdint.h>

#define PACKET_SIZE 6U
#define SYNC_BYTE 0xAAU

uint8_t crc8(const uint8_t *data, uint16_t len);

void encode_packet(uint16_t seq,
                   uint16_t sample,
                   uint8_t packet[PACKET_SIZE]);

#endif
