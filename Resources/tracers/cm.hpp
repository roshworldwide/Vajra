// Records steps of a C++ program on fd 4. Included ahead of the learner's file; never part of what they wrote.
#pragma once
#include <algorithm>
#include <array>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <exception>
#include <iostream>
#include <map>
#include <memory>
#include <optional>
#include <queue>
#include <set>
#include <stack>
#include <string>
#include <string_view>
#include <tuple>
#include <type_traits>
#include <unordered_map>
#include <vector>
#include <fcntl.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <pthread.h>
#include <unistd.h>
namespace cm_ { inline void* gone[65536]; inline size_t slot(const void* p) { return ((size_t)p >> 4) & 65535; } }
void* operator new(size_t n) { void* p = malloc(n ? n : 1); if (!p) throw std::bad_alloc(); auto& g = cm_::gone[cm_::slot(p)]; if (g == p) g = nullptr; return p; }
void operator delete(void* p) noexcept { if (p) cm_::gone[cm_::slot(p)] = p; free(p); }
void operator delete(void* p, size_t) noexcept { operator delete(p); }
namespace cm_ {
inline int depth = -1, frames = 0, count = 0, last = 0, cap = 3000;
inline std::vector<int> stack;
inline std::vector<std::string> names;
inline std::string pending;
inline std::map<const void*, int>* ids = new std::map<const void*, int>;
inline int id(const void* p) { auto [i, fresh] = ids->try_emplace(p, (int)ids->size() + 1); return i->second; }
struct Start { Start() { if (auto c = getenv("CM_CAP")) cap = atoi(c); if (auto p = getenv("CM_OUT")) { int f = open(p, O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0600); if (f >= 0) { dup2(f, 1); close(f); } } } };
inline Start start_;
inline bool readable(const void* p, size_t n) { char b[8]; mach_vm_size_t got = 0; return p && mach_vm_read_overwrite(mach_task_self(), (mach_vm_address_t)p, n < 8 ? (n ? n : 1) : 8, (mach_vm_address_t)b, &got) == KERN_SUCCESS; }
inline std::string quote(std::string_view v) { std::string s = "\""; size_t n = 0; for (char c : v) { if (n++ > 160) { s += "…"; break; } if (c == '"' || c == '\\') s += '\\', s += c; else if (c == '\n') s += "\\n"; else if (c == '\t') s += "\\t"; else if ((unsigned char)c < 32) s += "?"; else s += c; } return s + "\""; }
inline std::string json(const std::string& v) { std::string s = "\""; for (char c : v) { if (c == '"' || c == '\\') s += '\\', s += c; else if (c == '\n') s += "\\n"; else if (c == '\t') s += "\\t"; else if ((unsigned char)c < 32) s += ' '; else s += c; } return s + "\""; }
template <class T, template <class...> class U> struct is : std::false_type {};
template <template <class...> class U, class... A> struct is<U<A...>, U> : std::true_type {};
template <class T> concept Range = requires(const T& t) { t.begin(); t.end(); ++(*new decltype(t.begin())(t.begin())); };
template <class T> concept Mapped = Range<T> && requires { typename T::key_type; typename T::mapped_type; };
template <class T> concept Keyed = Range<T> && requires { typename T::key_type; };
template <class T> concept Smart = is<T, std::unique_ptr>::value || is<T, std::shared_ptr>::value;
template <class T> concept Adapter = is<T, std::stack>::value || is<T, std::queue>::value || is<T, std::priority_queue>::value;
template <class A> const auto& inside(const A& a) { struct H : A { static const auto& get(const A& q) { return q.*(&H::c); } }; return H::get(a); }
inline std::string* fields = nullptr; inline std::string raw;
inline void note(const char* f, ...) { char b[600]; va_list a; va_start(a, f); int n = vsnprintf(b, sizeof b, f, a); va_end(a); if (n > 0) raw.append(b, std::min(n, 599)); }
/// Turns the compiler's own description of a struct into "{a: 1, b: 2}", first level only.
inline std::string body(const std::string& r) { std::string out = "{"; size_t i = 0; int k = 0; while (i < r.size()) { size_t e = r.find('\n', i); if (e == std::string::npos) e = r.size(); std::string l = r.substr(i, e - i); i = e + 1; if (l.size() < 3 || l[0] != ' ' || l[2] == ' ') continue; size_t q = l.find(" = "); std::string head = l.substr(2, (q == std::string::npos ? l.size() : q) - 2); size_t sp = head.find_last_of(' '); std::string nm = sp == std::string::npos ? head : head.substr(sp + 1); if (nm == "{" ) { size_t s2 = head.find_last_of(' ', sp - 1); nm = head.substr(s2 + 1, sp - s2 - 1); } if (nm == "}" || nm.empty()) continue; std::string v = q == std::string::npos ? "…" : l.substr(q + 3); if (v == "{") v = "…"; out += (k++ ? ", " : "") + nm + ": " + v; if (k > 10) break; } return out + "}"; }
template <class T> void put(std::string& s, const T& v, int d) {
    if (s.size() > 1400) return;
    if constexpr (std::is_same_v<T, bool>) { unsigned char b; memcpy(&b, &v, 1); s += b == 0xAA ? "not set" : b ? "true" : "false"; }
    else if constexpr (std::is_same_v<T, char>) { if ((unsigned char)v == 0xAA) { s += "not set"; return; } s += '\''; if (v == '\n') s += "\\n"; else if ((unsigned char)v < 32) s += "?"; else s += v; s += '\''; }
    else if constexpr (std::is_enum_v<T>) s += std::to_string((long long)v);
    else if constexpr (std::is_same_v<T, __int128> || std::is_same_v<T, unsigned __int128>) { auto x = v; bool n = std::is_same_v<T, __int128> && x < 0; if (n) x = -x; std::string t; do t += '0' + (int)(x % 10); while (x /= 10); if (n) t += '-'; std::reverse(t.begin(), t.end()); s += t; }
    else if constexpr (std::is_integral_v<T>) { if (sizeof(T) >= 4 && v == (T)0xAAAAAAAAAAAAAAAAull) s += "not set"; else s += std::to_string(v); }
    else if constexpr (std::is_floating_point_v<T>) { unsigned char b[sizeof(T)]; memcpy(b, &v, sizeof v); if (b[0] == 0xAA && b[1] == 0xAA && b[2] == 0xAA && b[3] == 0xAA) { s += "not set"; return; } char t[48]; snprintf(t, sizeof t, "%.10g", (double)v); s += t; }
    else if constexpr (std::is_convertible_v<const T&, std::string_view>) { if constexpr (std::is_pointer_v<T>) { if (!readable((const void*)v, 1)) { s += v ? "not set" : "null"; return; } } s += quote(v); }
    else if constexpr (std::is_array_v<T>) { s += '['; size_t n = 0; for (auto& x : v) { if (n) s += ", "; if (n++ >= 48) { s += "…"; break; } put(s, x, d + 1); } s += ']'; }
    else if constexpr (is<T, std::pair>::value) { s += '('; put(s, v.first, d + 1); s += ", "; put(s, v.second, d + 1); s += ')'; }
    else if constexpr (is<T, std::tuple>::value) { s += '('; std::apply([&](auto&... x) { int n = 0; ((s += n++ ? ", " : "", put(s, x, d + 1)), ...); }, v); s += ')'; }
    else if constexpr (is<T, std::optional>::value) { if (v) put(s, *v, d + 1); else s += "none"; }
    else if constexpr (Adapter<T>) { auto c = inside(v); if constexpr (is<T, std::priority_queue>::value) { auto k = c; T q = v; s += '['; for (int n = 0; !q.empty(); q.pop()) { if (n) s += ", "; if (n++ >= 32) { s += "…"; break; } put(s, q.top(), d + 1); } s += ']'; } else put(s, c, d); }
    else if constexpr (Mapped<T>) { s += '{'; int n = 0; for (auto& [k, x] : v) { if (n) s += ", "; if (n++ >= 48) { s += "…"; break; } put(s, k, d + 1); s += ": "; put(s, x, d + 1); } s += '}'; }
    else if constexpr (Range<T>) { bool k = Keyed<T>; s += k ? '{' : '['; int n = 0; for (auto i = v.begin(); i != v.end(); ++i) { if (n) s += ", "; if (n++ >= 48) { s += "…"; break; } if constexpr (std::is_same_v<T, std::vector<bool>>) s += *i ? "1" : "0"; else put(s, *i, d + 1); } s += k ? '}' : ']'; }
    else if constexpr (Smart<T>) put(s, v.get(), d);
    else if constexpr (std::is_pointer_v<T>) { using E = std::remove_cv_t<std::remove_pointer_t<T>>; if constexpr (std::is_function_v<E>) s += "function"; else { const void* p = (const void*)v; if (!p) { s += "null"; return; } if (!readable(p, 1)) { s += "not set"; return; } if (gone[slot(p)] == p) { s += "freed"; return; } s += "#" + std::to_string(id(p)); if constexpr (std::is_class_v<E>) { if (d == 0) { s += " "; put(s, *v, 1); } } else if constexpr (std::is_arithmetic_v<E>) { if (d == 0) { s += " → "; put(s, *v, 1); } } } }
    else if constexpr (std::is_class_v<T> && !std::is_union_v<T>) { if (d > 2) { s += "{…}"; return; } if constexpr (std::is_empty_v<T> || requires { &T::operator(); }) s += "function"; else if constexpr (std::is_standard_layout_v<T> || std::is_aggregate_v<T>) { raw.clear(); __builtin_dump_struct(&v, note); s += body(raw); } else s += "{…}"; }
    else s += "…";
}
template <class T> const char* kind() {
    using U = std::remove_cvref_t<T>;
    if constexpr (std::is_same_v<U, bool>) return "bool"; else if constexpr (std::is_same_v<U, char>) return "char"; else if constexpr (std::is_same_v<U, int>) return "int"; else if constexpr (std::is_same_v<U, long long>) return "long long"; else if constexpr (std::is_same_v<U, size_t>) return "size_t"; else if constexpr (std::is_integral_v<U>) return "integer";
    else if constexpr (std::is_floating_point_v<U>) return "double"; else if constexpr (std::is_convertible_v<const U&, std::string_view>) return "string"; else if constexpr (std::is_array_v<U>) return "array"; else if constexpr (is<U, std::vector>::value) return "vector"; else if constexpr (is<U, std::pair>::value) return "pair"; else if constexpr (is<U, std::stack>::value) return "stack"; else if constexpr (is<U, std::queue>::value) return "queue"; else if constexpr (is<U, std::priority_queue>::value) return "priority queue"; else if constexpr (is<U, std::deque>::value) return "deque";
    else if constexpr (Mapped<U>) return "map"; else if constexpr (Keyed<U>) return "set"; else if constexpr (Range<U>) return "list"; else if constexpr (std::is_pointer_v<U> || Smart<U>) return "pointer"; else return "object";
}
inline void add(std::string&) {}
template <class T, class... R> void add(std::string& s, const char* n, const T& v, const R&... r) {
    std::string t; put(t, v, 0); if (t.size() > 1400) { t.resize(1400); while (!t.empty() && (t.back() & 0xC0) == 0x80) t.pop_back(); if (!t.empty() && (t.back() & 0x80)) t.pop_back(); t += "…"; }
    const void* p = nullptr; if constexpr (std::is_pointer_v<T>) p = (const void*)v; else if constexpr (Smart<T>) p = v.get(); else if constexpr (Range<T> || std::is_array_v<T> || Adapter<T>) p = &v;
    if (s.size() > 1) s += ','; s += "[" + json(n) + "," + json(kind<T>()) + "," + json(t) + "," + (p && t != "not set" && t.size() && t[0] != '"' ? std::to_string(id(p)) : "0") + "]"; add(s, r...);
}
inline void send(const char* e, int p, int line, const std::string& v, const std::string& extra = "") {
    if (!pthread_main_np() || depth < 0) return; std::cout.flush(); fflush(stdout); last = line;
    std::string s = std::string("{\"e\":\"") + e + "\",\"p\":" + std::to_string(p) + ",\"l\":" + std::to_string(line) + ",\"d\":" + std::to_string(depth) + ",\"f\":" + json(names.back()) + ",\"fr\":" + std::to_string(stack.back()) + ",\"v\":[" + v + "],\"o\":" + std::to_string((long long)lseek(1, 0, SEEK_END)) + extra + "}\n";
    for (size_t i = 0; i < s.size();) { ssize_t n = write(4, s.data() + i, s.size() - i); if (n <= 0) break; i += n; }
    if (++count >= cap) { std::cout.flush(); fflush(stdout); const char* c = "{\"e\":\"cut\"}\n"; write(4, c, strlen(c)); _exit(0); }
}
template <class... A> int L(int p, int line, const A&... a) { std::string s; add(s, a...); send("line", p, line, s); return 0; }
struct F { bool main; int x;
    template <class... A> F(const char* n, int p, int line, const A&... a) : main(pthread_main_np()), x(std::uncaught_exceptions()) { if (!main) return; ++depth; stack.push_back(++frames); names.push_back(n); if (depth) { std::string s; add(s, a...); send("call", p, line, s); } }
    ~F() { if (!main) return; if (std::uncaught_exceptions() > x) send("exception", 0, last, "", ",\"x\":\"This call ends because of an exception.\""); else send("return", 0, last, "", pending.empty() ? "" : ",\"r\":" + pending); pending.clear(); --depth; stack.pop_back(); names.pop_back(); }
};
template <class T> T&& R(int line, T&& v) { if (pthread_main_np()) { last = line; std::string t; put(t, v, 0); pending = "[" + json(kind<T>()) + "," + json(t) + "]"; } return std::forward<T>(v); }
}
