/* Prototype: Git fsmonitor hook (version 2) for Watchman, without Perl or the watchman CLI.
 * Talks JSON to the Watchman socket named by $WATCHMAN_SOCK. Not hardened. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>
#include <sys/un.h>

static char *request(const char *sock, const char *req) {
    int fd = socket(AF_UNIX, SOCK_STREAM, 0);
    struct sockaddr_un a = {0};
    a.sun_family = AF_UNIX;
    strncpy(a.sun_path, sock, sizeof a.sun_path - 1);
    if (fd < 0 || connect(fd, (struct sockaddr *)&a, sizeof a) != 0) { perror("watchman socket"); exit(1); }
    size_t n = strlen(req);
    if (write(fd, req, n) != (ssize_t)n) exit(1);
    size_t cap = 1 << 16, len = 0;
    char *buf = malloc(cap);
    for (;;) {
        if (len + 4096 > cap) buf = realloc(buf, cap *= 2);
        ssize_t r = read(fd, buf + len, cap - len - 1);
        if (r <= 0) break;
        len += r;
        if (buf[len - 1] == '\n') break;
    }
    buf[len] = 0;
    close(fd);
    return buf;
}

static void json_escape(const char *s, char *out) {
    for (; *s; s++) { if (*s == '"' || *s == '\\') *out++ = '\\'; *out++ = *s; }
    *out = 0;
}

/* Copy the JSON string starting after the opening quote at p to stdout, unescaped; return the char after the closing quote. */
static const char *put_string(const char *p, FILE *o) {
    for (; *p && *p != '"'; p++) {
        if (*p != '\\') { fputc(*p, o); continue; }
        p++;
        switch (*p) {
        case 'n': fputc('\n', o); break; case 't': fputc('\t', o); break; case 'r': fputc('\r', o); break;
        case 'b': fputc('\b', o); break; case 'f': fputc('\f', o); break;
        case 'u': {
            unsigned c = 0; sscanf(p + 1, "%4x", &c); p += 4;
            if (c < 0x80) fputc(c, o);
            else if (c < 0x800) { fputc(0xC0 | (c >> 6), o); fputc(0x80 | (c & 0x3F), o); }
            else { fputc(0xE0 | (c >> 12), o); fputc(0x80 | ((c >> 6) & 0x3F), o); fputc(0x80 | (c & 0x3F), o); }
            break; }
        default: fputc(*p, o);
        }
    }
    return *p ? p + 1 : p;
}

static void everything(const char *sock, const char *root_esc) {
    char req[8192];
    snprintf(req, sizeof req, "[\"watch\", \"%s\"]\n", root_esc); free(request(sock, req));
    snprintf(req, sizeof req, "[\"clock\", \"%s\", {\"sync_timeout\": 60000}]\n", root_esc);
    char *r = request(sock, req), *c = strstr(r, "\"clock\":\"");
    if (!c) { fprintf(stderr, "watchman: %s", r); exit(1); }
    put_string(c + 9, stdout); fputc(0, stdout); fputs("/", stdout); fputc(0, stdout);
}

int main(int argc, char **argv) {
    const char *sock = getenv("WATCHMAN_SOCK");
    char root[4096], root_esc[8192], tok_esc[512], req[16384];
    if (argc < 3 || strcmp(argv[1], "2") || !sock || !getcwd(root, sizeof root)) { fprintf(stderr, "usage: hook 2 <token>, with WATCHMAN_SOCK set\n"); return 1; }
    json_escape(root, root_esc);
    if (strncmp(argv[2], "c:", 2)) { everything(sock, root_esc); return 0; }
    json_escape(argv[2], tok_esc);
    snprintf(req, sizeof req, "[\"query\", \"%s\", {\"since\": \"%s\", \"fields\": [\"name\"]}]\n", root_esc, tok_esc);
    char *r = request(sock, req);
    char *files = strstr(r, "\"files\":[");
    if (strstr(r, "\"error\"") || !files || strstr(r, "\"is_fresh_instance\":true")) { everything(sock, root_esc); return 0; }
    /* the clock is a top-level key: look for it outside the files array */
    char *end = files + 9; int depth = 1, in = 0;
    for (; *end && depth; end++) { if (in) { if (*end == '\\') end++; else if (*end == '"') in = 0; } else if (*end == '"') in = 1; else if (*end == ']') depth--; }
    char *c = strstr(end, "\"clock\":\""); 
    if (!c) { char save = *files; *files = 0; c = strstr(r, "\"clock\":\""); *files = save; }
    if (!c) { everything(sock, root_esc); return 0; }
    put_string(c + 9, stdout); fputc(0, stdout);
    for (const char *p = files + 9; p < end && *p; ) { if (*p == '"') { p = put_string(p + 1, stdout); fputc(0, stdout); } else p++; }
    return 0;
}
