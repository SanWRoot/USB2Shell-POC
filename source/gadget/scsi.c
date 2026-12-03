#include "scsi.h"
#include <stdlib.h>
#include <string.h>

static const uint8_t inquiry_data[] = {
    0x00, 0x00, 0x06, 0x02, 0x5C, 0x00, 0x00, 0x00,
    'A', 'T', 'A', ' ', ' ', ' ', ' ', ' ',
    'U', 'S', 'B', '2', 'S', 'H', 'E', 'L', 'L', ' ', ' ', ' ', ' ', ' ', ' ', ' ',
    '0', '0', '0', '1'
};

static int handle_inquiry(struct scsi_result *out)
{
    size_t n = sizeof(inquiry_data);
    out->data = malloc(n);
    if (!out->data) return -1;
    memcpy(out->data, inquiry_data, n);
    out->len = n;
    return 0;
}

static int handle_mode_sense(struct scsi_result *out)
{
    uint8_t buf[16];
    memset(buf, 0, sizeof(buf));
    buf[0] = 0x00;
    buf[1] = 0x0A;
    buf[2] = 0x00;
    buf[3] = 0x00;
    buf[4] = 0x00;
    buf[5] = 0x40;
    buf[6] = 0x00;
    buf[7] = 0x40;
    out->data = malloc(sizeof(buf));
    if (!out->data) return -1;
    memcpy(out->data, buf, sizeof(buf));
    out->len = sizeof(buf);
    return 0;
}

int scsi_handle(const uint8_t *cdb, struct scsi_result *out)
{
    memset(out, 0, sizeof(*out));
    switch (cdb[0]) {
    case OP_INQUIRY:
        return handle_inquiry(out);
    case OP_MODE_SENSE_10:
        return handle_mode_sense(out);
    default:
        return 0;
    }
}

void scsi_free(struct scsi_result *r)
{
    if (r->data) {
        free(r->data);
        r->data = NULL;
    }
    r->len = 0;
}