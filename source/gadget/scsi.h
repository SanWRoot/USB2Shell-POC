#ifndef SCSI_H
#define SCSI_H

#include <stdint.h>
#include <stddef.h>

#define OP_INQUIRY 0x12
#define OP_MODE_SENSE_10 0x5A
#define OP_MODE_SELECT_10 0x55

struct scsi_result {
    uint8_t *data;
    size_t len;
};

int scsi_handle(const uint8_t *cdb, struct scsi_result *out);
void scsi_free(struct scsi_result *r);

#endif