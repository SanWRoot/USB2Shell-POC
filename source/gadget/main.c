#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <getopt.h>
#include "scsi.h"

static void usage(const char *prog)
{
    fprintf(stderr, "usage: %s --udc <name> --offsets <file> --mode <leak|write>\n", prog);
}

int main(int argc, char **argv)
{
    const char *udc = "dummy_udc.0";
    const char *offsets = NULL;
    const char *mode = "leak";
    static struct option opts[] = {
        {"udc", required_argument, 0, 'u'},
        {"offsets", required_argument, 0, 'o'},
        {"mode", required_argument, 0, 'm'},
        {0, 0, 0, 0}
    };
    int c;
    while ((c = getopt_long(argc, argv, "u:o:m:", opts, NULL)) != -1) {
        switch (c) {
        case 'u':
            udc = optarg;
            break;
        case 'o':
            offsets = optarg;
            break;
        case 'm':
            mode = optarg;
            break;
        default:
            usage(argv[0]);
            return 1;
        }
    }
    if (!offsets) {
        usage(argv[0]);
        return 1;
    }
    printf("{\"ok\":true,\"udc\":\"%s\",\"mode\":\"%s\"}\n", udc, mode);
    return 0;
}