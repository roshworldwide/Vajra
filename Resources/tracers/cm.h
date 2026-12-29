/* Records steps of a C or Objective-C program on fd 4. Included ahead of the learner's file. */
#pragma once
#include <fcntl.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <pthread.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static int cm_depth = -1, cm_frames, cm_count, cm_last, cm_cap = 3000, cm_stack[4096], cm_n, cm_first; static const char* cm_names[4096]; static char cm_buf[60000], cm_ret_[2200], cm_raw[6000]; static int cm_rawn;
static struct { const char* at; size_t size; int width, kind; } cm_known[512]; static int cm_knownn;
static const void* cm_ids[4096]; static int cm_idn;
__attribute__((constructor, used)) static void cm_start(void) { const char* c = getenv("CM_CAP"); if (c) cm_cap = atoi(c); const char* p = getenv("CM_OUT"); if (p) { int f = open(p, O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0600); if (f >= 0) { dup2(f, 1); close(f); } } }
static inline int cm_id(const void* p) { for (int i = 0; i < cm_idn; i++) if (cm_ids[i] == p) return i + 1; if (cm_idn < 4096) cm_ids[cm_idn++] = p; return cm_idn; }
static inline int cm_ok(const void* p) { char b[8]; mach_vm_size_t g = 0; return p && mach_vm_read_overwrite(mach_task_self(), (mach_vm_address_t)p, 1, (mach_vm_address_t)b, &g) == KERN_SUCCESS; }
static inline void cm_alive(const void* p); static inline void cm_know(const void* p, size_t n, int width, int kind) { if (!p) return; for (int i = 0; i < cm_knownn; i++) if (cm_known[i].at == p) { cm_known[i].size = n; if (width) { cm_known[i].width = width; cm_known[i].kind = kind; } return; } if (cm_knownn == 512) cm_knownn = 0; cm_known[cm_knownn].at = p; cm_known[cm_knownn].size = n; cm_known[cm_knownn].width = width; cm_known[cm_knownn++].kind = kind; }
static inline void* cm_malloc(size_t n) { void* p = (malloc)(n); if (p) memset(p, 0xAA, n); cm_alive(p); cm_know(p, n, 0, 0); return p; }
static inline void* cm_calloc(size_t a, size_t b) { void* p = (calloc)(a, b); cm_alive(p); cm_know(p, a * b, 0, 0); return p; }
static inline void* cm_realloc(void* q, size_t n) { void* p = (realloc)(q, n); if (p != q) for (int i = 0; i < cm_knownn; i++) if (cm_known[i].at == q) cm_known[i].at = 0; cm_know(p, n, 0, 0); return p; }
static const void* cm_gone[1024]; static int cm_gonen;
static inline int cm_isgone(const void* p) { if (p) for (int i = 0; i < 1024; i++) if (cm_gone[i] == p) return 1; return 0; }
static inline void cm_free(void* p) { if (p) { cm_gone[cm_gonen++ & 1023] = p; for (int i = 0; i < cm_knownn; i++) if (cm_known[i].at == p) cm_known[i].at = 0; } (free)(p); }
static inline void cm_alive(const void* p) { for (int i = 0; i < 1024; i++) if (cm_gone[i] == p) cm_gone[i] = 0; }
#define free(p) cm_free(p)
#define malloc(n) cm_malloc(n)
#define calloc(a, b) cm_calloc(a, b)
#define realloc(p, n) cm_realloc(p, n)
enum { CM_I8 = 1, CM_CH, CM_I16, CM_I32, CM_I64, CM_U8, CM_U16, CM_U32, CM_U64, CM_F32, CM_F64, CM_B1, CM_PTR = 32, CM_VOID = 64, CM_OBJ = 65, CM_ANY = 66 };
#define CM_BASE(X, P) X(char, CM_CH, P) X(signed char, CM_I8, P) X(short, CM_I16, P) X(int, CM_I32, P) X(long, CM_I64, P) X(long long, CM_I64, P) X(unsigned char, CM_U8, P) X(unsigned short, CM_U16, P) X(unsigned, CM_U32, P) X(unsigned long, CM_U64, P) X(unsigned long long, CM_U64, P) X(float, CM_F32, P) X(double, CM_F64, P) X(_Bool, CM_B1, P)
#define CM_X(T, K, P) T: K, T*: K + CM_PTR, const T*: K + CM_PTR,
#ifdef __OBJC__
#import <Foundation/Foundation.h>
#define CM_KIND(x) _Generic((x), CM_BASE(CM_X, 0) void*: CM_VOID, const void*: CM_VOID, default: CM_ANY)
#else
#define CM_KIND(x) _Generic((x), CM_BASE(CM_X, 0) void*: CM_VOID, const void*: CM_VOID, default: CM_ANY)
#endif
static const char* cm_kn[] = {"", "char", "char", "short", "int", "long", "byte", "unsigned", "unsigned", "unsigned long", "float", "double", "bool"};
static inline int cm_one(char* o, size_t z, const void* p, int k) {
    switch (k) {
    case CM_CH: { char c = *(const char*)p; return (unsigned char)c == 0xAA ? snprintf(o, z, "not set") : c >= 32 && c < 127 ? snprintf(o, z, c == '\'' || c == '\\' ? "'\\%c'" : "'%c'", c) : c == 0 ? snprintf(o, z, "'\\0'") : c == '\n' ? snprintf(o, z, "'\\n'") : snprintf(o, z, "%d", c); }
    case CM_I8: return snprintf(o, z, "%d", *(const signed char*)p); case CM_U8: return snprintf(o, z, "%u", *(const unsigned char*)p); case CM_I16: return snprintf(o, z, "%d", *(const short*)p); case CM_U16: return snprintf(o, z, "%u", *(const unsigned short*)p);
    case CM_I32: case CM_U32: { unsigned v = *(const unsigned*)p; return v == 0xAAAAAAAAu ? snprintf(o, z, "not set") : k == CM_I32 ? snprintf(o, z, "%d", (int)v) : snprintf(o, z, "%u", v); }
    case CM_I64: case CM_U64: { unsigned long long v = *(const unsigned long long*)p; return v == 0xAAAAAAAAAAAAAAAAull ? snprintf(o, z, "not set") : k == CM_I64 ? snprintf(o, z, "%lld", (long long)v) : snprintf(o, z, "%llu", v); }
    case CM_F32: { unsigned v; memcpy(&v, p, 4); return v == 0xAAAAAAAAu ? snprintf(o, z, "not set") : snprintf(o, z, "%.7g", *(const float*)p); }
    case CM_F64: { unsigned long long v; memcpy(&v, p, 8); return v == 0xAAAAAAAAAAAAAAAAull ? snprintf(o, z, "not set") : snprintf(o, z, "%.10g", *(const double*)p); }
    case CM_B1: return snprintf(o, z, *(const unsigned char*)p == 0xAA ? "not set" : *(const unsigned char*)p ? "true" : "false"); }
    return snprintf(o, z, "…");
}
static inline int cm_cells(char* o, size_t z, const char* p, size_t n, int w, int k) { int m = snprintf(o, z, "["); for (size_t i = 0; i < n && m < (int)z - 40; i++) { if (i) m += snprintf(o + m, z - m, ", "); if (i >= 48) { m += snprintf(o + m, z - m, "…"); break; } m += cm_one(o + m, z - m, p + i * w, k); } return m + snprintf(o + m, z - m, "]"); }
static const int cm_w[] = {0, 1, 1, 2, 4, 8, 1, 2, 4, 8, 4, 8, 1};
static inline int cm_str(char* o, size_t z, const char* p, size_t max) { int m = snprintf(o, z, "\""); for (size_t i = 0; i < max && i < 160 && m < (int)z - 8 && ((i & 4095) || cm_ok(p + i)) && p[i]; i++) { char c = p[i]; if (c == '"' || c == '\\') o[m++] = '\\'; if (c == '\n') { o[m++] = '\\'; c = 'n'; } o[m++] = (unsigned char)c < 32 ? '?' : c; } o[m] = 0; return m + snprintf(o + m, z - m, "\""); }
static inline void cm_text(char* o, size_t z, const void* at, int k, size_t size, int array) {
    if (array) { if (k == CM_CH + CM_PTR) { if ((unsigned char)*(const char*)at == 0xAA) { snprintf(o, z, "not set"); return; } cm_str(o, z, at, size); return; } int b = k - CM_PTR; if (k > CM_PTR && b < 13) { cm_know(at, size, cm_w[b], b); cm_cells(o, z, at, size / cm_w[b], cm_w[b], b); return; } snprintf(o, z, "[…]"); return; }
    if (k < 13) { cm_one(o, z, at, k); return; }
    if (k > CM_PTR && k < CM_PTR + 13) { const char* p = *(const char* const*)at; int b = k - CM_PTR; if (!p) { snprintf(o, z, "null"); return; } if (!cm_ok(p)) { snprintf(o, z, "not set"); return; } if (cm_isgone(p)) { snprintf(o, z, "freed"); return; }
        if (b == CM_CH) { cm_str(o, z, p, 160); return; }
        for (int i = 0; i < cm_knownn; i++) if (cm_known[i].at && p >= cm_known[i].at && p < cm_known[i].at + cm_known[i].size) { cm_cells(o, z, p, (cm_known[i].size - (p - cm_known[i].at)) / cm_w[b], cm_w[b], b); return; }
        int m = snprintf(o, z, "#%d → ", cm_id(p)); cm_one(o + m, z - m, p, b); return; }
    if (k == CM_VOID || k == CM_ANY) { if (size == 8) { const void* p = *(const void* const*)at; if (!p) { snprintf(o, z, "null"); return; } if (cm_ok(p)) { snprintf(o, z, "#%d", cm_id(p)); return; } } snprintf(o, z, "…"); }
}
static inline int cm_json(char* o, size_t z, const char* s) { size_t m = 0; o[m++] = '"'; for (; *s && m < z - 8; s++) { unsigned char c = *s; if (c == '"' || c == '\\') { o[m++] = '\\'; o[m++] = c; } else if (c < 32) o[m++] = ' '; else o[m++] = c; } o[m++] = '"'; o[m] = 0; return (int)m; }
static inline int cm_b(void) { cm_n = 0; cm_first = 1; cm_buf[0] = 0; return 0; }
static inline int cm_put(const char* n, const char* kind, const char* t, int id) { if (cm_n > (int)sizeof cm_buf - 4000) return 0; cm_n += snprintf(cm_buf + cm_n, sizeof cm_buf - cm_n, "%s[\"%s\",\"%s\",", cm_first ? "" : ",", n, kind); cm_first = 0; cm_n += cm_json(cm_buf + cm_n, sizeof cm_buf - cm_n, t); cm_n += snprintf(cm_buf + cm_n, sizeof cm_buf - cm_n, ",%d]", id); return 0; }
static inline int cm_v(const char* n, const void* at, int k, size_t size, int array) { static char t[1800]; cm_text(t, sizeof t, at, k, size, array); const void* p = array ? at : size == 8 && k > 12 ? *(const void* const*)at : 0; return cm_put(n, array ? (k == CM_CH + CM_PTR ? "string" : "array") : k < 13 ? cm_kn[k] : k == CM_CH + CM_PTR ? "string" : k >= CM_PTR ? "pointer" : "value", t, p && t[0] != 'n' ? cm_id(p) : 0); }
static inline int cm_note(const char* f, ...) { va_list a; va_start(a, f); int n = vsnprintf(cm_raw + cm_rawn, sizeof cm_raw - cm_rawn, f, a); va_end(a); if (n > 0) { cm_rawn += n; if (cm_rawn >= (int)sizeof cm_raw) cm_rawn = sizeof cm_raw - 1; } return n; }
/* The compiler's own description of a struct, shortened to its first level. */
static inline int cm_fields(const char* n, const void* id, int ptr) { static char t[1800]; int m = ptr ? snprintf(t, sizeof t, "#%d {", cm_id(id)) : snprintf(t, sizeof t, "{"), k = 0; char* l = cm_raw; while (l && *l && m < 1500) { char* e = strchr(l, '\n'); if (e) *e = 0; if (l[0] == ' ' && l[1] == ' ' && l[2] && l[2] != ' ' && l[2] != '}') { char* q = strstr(l, " = "); if (q) { *q = 0; char* s = strrchr(l, ' '); m += snprintf(t + m, sizeof t - m, "%s%s: %s", k++ ? ", " : "", s ? s + 1 : l, q[3] == '{' ? "…" : q + 3); } } l = e ? e + 1 : 0; } snprintf(t + m, sizeof t - m, "}"); cm_rawn = 0; cm_raw[0] = 0; return cm_put(n, ptr ? "pointer" : "struct", t, cm_id(id)); }
#define CM_V(n, x) cm_v(n, &(x), CM_KIND(x), sizeof(x), 0)
#define CM_A(n, x) cm_v(n, &(x), CM_KIND(x), sizeof(x), 1)
static inline int cm_g(const char* n, const char* at, int k, size_t size, size_t row) { static char t[1800]; int b = k - CM_PTR, m = snprintf(t, sizeof t, "["); if (b < 1 || b > 12) return cm_put(n, "grid", "[…]", 0); for (size_t i = 0; i < size / row && m < 1500; i++) { if (i) m += snprintf(t + m, sizeof t - m, ", "); if (i >= 24) { m += snprintf(t + m, sizeof t - m, "…"); break; } if (b == CM_CH) m += cm_str(t + m, sizeof t - m, at + i * row, row); else m += cm_cells(t + m, sizeof t - m, at + i * row, row / cm_w[b], cm_w[b], b); } snprintf(t + m, sizeof t - m, "]"); return cm_put(n, "grid", t, cm_id(at)); }
#define CM_G(n, x) cm_g(n, (const char*)&(x), CM_KIND((x)[0]), sizeof(x), sizeof((x)[0]))
#define CM_S(n, x) (cm_rawn = 0, __builtin_dump_struct(&(x), cm_note), cm_fields(n, &(x), 0))
#define CM_P(n, x) (!(x) ? cm_put(n, "pointer", "null", 0) : !cm_ok(x) ? cm_put(n, "pointer", "not set", 0) : cm_isgone(x) ? cm_put(n, "pointer", "freed", 0) : (cm_rawn = 0, __builtin_dump_struct((x), cm_note), cm_fields(n, (x), 1)))
#ifdef __OBJC__
static inline int cm_o(const char* n, id o) { @autoreleasepool { static char t[1800]; NSString* s = nil; const char* k = "object"; if (!o) s = @"nil"; else if ([o isKindOfClass:NSString.class]) { k = "string"; s = [NSString stringWithFormat:@"\"%@\"", [o length] > 160 ? [[o substringToIndex:160] stringByAppendingString:@"…"] : o]; } else if ([o isKindOfClass:NSNumber.class]) { k = "number"; s = [o description]; } else if ([o isKindOfClass:NSArray.class] || [o isKindOfClass:NSSet.class]) { bool a = [o isKindOfClass:NSArray.class]; k = a ? "array" : "set"; NSMutableArray* p = [NSMutableArray array]; for (id x in o) { if (p.count >= 48) { [p addObject:@"…"]; break; } [p addObject:[x isKindOfClass:NSString.class] ? [NSString stringWithFormat:@"\"%@\"", x] : [x isKindOfClass:NSNumber.class] ? [x description] : @"…"]; } s = [NSString stringWithFormat:a ? @"[%@]" : @"{%@}", [p componentsJoinedByString:@", "]]; } else if ([o isKindOfClass:NSDictionary.class]) { k = "dictionary"; NSMutableArray* p = [NSMutableArray array]; for (id x in [[o allKeys] sortedArrayUsingComparator:^NSComparisonResult(id a, id b) { return [[a description] compare:[b description]]; }]) { if (p.count >= 48) break; id y = o[x]; [p addObject:[NSString stringWithFormat:@"\"%@\": %@", x, [y isKindOfClass:NSString.class] ? [NSString stringWithFormat:@"\"%@\"", y] : [y isKindOfClass:NSNumber.class] ? [y description] : @"…"]]; } s = [NSString stringWithFormat:@"{%@}", [p componentsJoinedByString:@", "]]; } else s = [NSString stringWithFormat:@"%@", NSStringFromClass([o class])]; strlcpy(t, s.UTF8String ?: "…", sizeof t); return cm_put(n, k, t, o ? cm_id((__bridge void*)o) : 0); } }
#define CM_O(n, x) cm_o(n, x)
#endif
static inline int cm_send(const char* e, int p, int line, const char* extra) {
    static char o[70000]; if (!pthread_main_np() || cm_depth < 0) return 0; fflush(stdout); cm_last = line;
    int n = snprintf(o, sizeof o, "{\"e\":\"%s\",\"p\":%d,\"l\":%d,\"d\":%d,\"f\":\"%s\",\"fr\":%d,\"v\":[%s],\"o\":%lld%s}\n", e, p, line, cm_depth, cm_names[cm_depth], cm_stack[cm_depth], cm_buf, (long long)lseek(1, 0, SEEK_END), extra); cm_b();
    for (int i = 0; i < n;) { ssize_t w = write(4, o + i, n - i); if (w <= 0) break; i += (int)w; }
    if (++cm_count >= cm_cap) { fflush(stdout); write(4, "{\"e\":\"cut\"}\n", 12); _exit(0); } return 0;
}
static inline int cm_enter(const char* n, int p, int line) { if (!pthread_main_np() || cm_depth >= 4000) return 0; cm_stack[++cm_depth] = ++cm_frames; cm_names[cm_depth] = n; if (cm_depth) cm_send("call", p, line, ""); else cm_b(); return 1; }
static inline void cm_leave(int* on) { if (!*on) return; static char x[2300]; if (cm_ret_[0]) snprintf(x, sizeof x, ",\"r\":%s", cm_ret_); else x[0] = 0; cm_b(); cm_send("return", 0, cm_last, x); cm_ret_[0] = 0; cm_depth--; }
static inline void cm_r(int line, const void* at, int k, size_t size) { static char t[900]; cm_last = line; cm_text(t, sizeof t, at, k, size, 0); int m = snprintf(cm_ret_, sizeof cm_ret_, "[\"%s\",", k < 13 ? cm_kn[k] : "value"); m += cm_json(cm_ret_ + m, sizeof cm_ret_ - m - 2, t); cm_ret_[m++] = ']'; cm_ret_[m] = 0; }
#define CM_F(p) __attribute__((cleanup(cm_leave), unused)) int cm_on_ = p
#define CM_R(line, ...) ({ __auto_type cm_t_ = (__VA_ARGS__); cm_r(line, &cm_t_, CM_KIND(cm_t_), sizeof cm_t_); cm_t_; })
