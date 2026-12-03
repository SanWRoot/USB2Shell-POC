#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/ioctl.h>
#include <linux/usb/ch9.h>
#include <linux/usb/raw_gadget.h>
#include "scsi.h"

#define EP0_MAX 64
#define EP_MAX 512
#define BOT_CBW_SIGNATURE 0x43425355
#define BOT_CSW_SIGNATURE 0x53425355

struct bot_cbw {
    uint32_t signature;
    uint32_t tag;
    uint32_t data_len;
    uint8_t flags;
    uint8_t lun;
    uint8_t cb_len;
    uint8_t cb[16];
} __attribute__((packed));

struct bot_csw {
    uint32_t signature;
    uint32_t tag;
    uint32_t residue;
    uint8_t status;
} __attribute__((packed));

static int ep0_write(int fd, const void *data, size_t len)
{
    char buf[sizeof(struct usb_raw_ep_io) + EP0_MAX];
    struct usb_raw_ep_io *io = (struct usb_raw_ep_io *)buf;
    io->ep = 0;
    io->flags = 0;
    io->length = len;
    memcpy(io->data, data, len);
    return ioctl(fd, USB_RAW_IOCTL_EP0_WRITE, io);
}

static int ep_write(int fd, int ep, const void *data, size_t len)
{
    char buf[sizeof(struct usb_raw_ep_io) + EP_MAX];
    struct usb_raw_ep_io *io = (struct usb_raw_ep_io *)buf;
    io->ep = ep;
    io->flags = 0;
    io->length = len;
    memcpy(io->data, data, len);
    return ioctl(fd, USB_RAW_IOCTL_EP_WRITE, io);
}

static int ep_read(int fd, int ep, void *data, size_t len)
{
    char buf[sizeof(struct usb_raw_ep_io) + EP_MAX];
    struct usb_raw_ep_io *io = (struct usb_raw_ep_io *)buf;
    io->ep = ep;
    io->flags = 0;
    io->length = len;
    int rc = ioctl(fd, USB_RAW_IOCTL_EP_READ, io);
    if (rc >= 0)
        memcpy(data, io->data, io->length);
    return rc;
}

static void handle_control(int fd, struct usb_ctrlrequest *ctrl)
{
    uint8_t reply[EP0_MAX];
    memset(reply, 0, sizeof(reply));
    if (ctrl->bRequest == USB_REQ_GET_DESCRIPTOR) {
        if ((ctrl->wValue >> 8) == USB_DT_DEVICE) {
            reply[0] = 18; reply[1] = USB_DT_DEVICE;
            reply[2] = 0x00; reply[3] = 0x02;
            reply[4] = 0x00; reply[5] = 0x00;
            reply[6] = 0x00; reply[7] = EP0_MAX;
            reply[8] = 0x34; reply[9] = 0x12;
            reply[10] = 0x78; reply[11] = 0x56;
            reply[12] = 0x00; reply[13] = 0x01;
            reply[14] = 0x00; reply[15] = 0x00;
            reply[16] = 0x00; reply[17] = 0x01;
            ep0_write(fd, reply, 18);
            return;
        }
    }
    ep0_write(fd, reply, 0);
}

static void process_bot(int fd, int ep_in, int ep_out)
{
    struct bot_cbw cbw;
    struct bot_csw csw;
    struct scsi_result res;
    int rc = ep_read(fd, ep_out, &cbw, sizeof(cbw));
    
    if (rc < sizeof(cbw) || cbw.signature != BOT_CBW_SIGNATURE)
        return;

    memset(&csw, 0, sizeof(csw));
    csw.signature = BOT_CSW_SIGNATURE;
    csw.tag = cbw.tag;

    if (scsi_handle(cbw.cb, &res) == 0 && res.len > 0) {
        ep_write(fd, ep_in, res.data, res.len);
        scsi_free(&res);
    }

    if (cbw.cb[0] == 0x55) {
        uint8_t leak[64];
        int n = ep_read(fd, ep_out, leak, sizeof(leak));
        if (n > 0) {
            printf("{\"ok\":true,\"leak\":\"");
            for (int i = 0; i < n; i++)
                printf("%02x", leak[i]);
            printf("\"}\n");
            fflush(stdout);
        }
    }

    ep_write(fd, ep_in, &csw, sizeof(csw));
}

int main(int argc, char **argv)
{
    const char *udc = "dummy_udc.0";
    if (argc > 2 && strcmp(argv[1], "--udc") == 0)
        udc = argv[2];

    int fd = open("/dev/raw-gadget", O_RDWR);
    if (fd < 0) {
        printf("{\"ok\":false,\"error\":\"raw gadget open failed\"}\n");
        return 1;
    }

    struct usb_raw_init init;
    memset(&init, 0, sizeof(init));
    init.speed = USB_SPEED_HIGH;
    strncpy((char *)init.driver_name, "dummy_udc", UDC_NAME_LENGTH_MAX - 1);
    strncpy((char *)init.device_name, udc, UDC_NAME_LENGTH_MAX - 1);

    if (ioctl(fd, USB_RAW_IOCTL_INIT, &init) < 0) {
        printf("{\"ok\":false,\"error\":\"init failed\"}\n");
        return 1;
    }
    ioctl(fd, USB_RAW_IOCTL_RUN, 0);

    int ep_in = -1, ep_out = -1;
    struct usb_raw_control_event event;

    while (1) {
        if (ioctl(fd, USB_RAW_IOCTL_EVENT_FETCH, &event) < 0) {
            break;
        }
        
        if (event.type == USB_RAW_EVENT_CONNECT) {
            struct usb_endpoint_descriptor ep_desc;
            memset(&ep_desc, 0, sizeof(ep_desc));
            ep_desc.bLength = USB_DT_ENDPOINT_SIZE;
            ep_desc.bDescriptorType = USB_DT_ENDPOINT;
            ep_desc.bEndpointAddress = USB_DIR_IN | 1;
            ep_desc.bmAttributes = USB_ENDPOINT_XFER_BULK;
            ep_desc.wMaxPacketSize = EP_MAX;
            ep_in = ioctl(fd, USB_RAW_IOCTL_EP_ENABLE, &ep_desc);

            ep_desc.bEndpointAddress = USB_DIR_OUT | 2;
            ep_out = ioctl(fd, USB_RAW_IOCTL_EP_ENABLE, &ep_desc);
        } 
        else if (event.type == USB_RAW_EVENT_CONTROL) {
            handle_control(fd, (struct usb_ctrlrequest *)event.data);
        } 
        else if (event.type == USB_RAW_EVENT_EP) {
            process_bot(fd, ep_in, ep_out);
        }
    }

    close(fd);
    return 0;
}