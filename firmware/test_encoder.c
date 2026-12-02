#include <stdio.h>
#include "protocol.h"

int main(void)
{
    uint8_t packet[PACKET_SIZE];

    for (uint16_t i = 0; i < 1000; i++) {
        encode_packet(i, i * 3, packet);

        if (fwrite(packet, 1, PACKET_SIZE, stdout)
            != PACKET_SIZE) {
            return 1;
        }
    }

    return 0;
}
