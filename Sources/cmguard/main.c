// cmguard: owns one learner or compiler process on behalf of Code Mastery.
//
//   cmguard <owner-pid> <tty 0|1> <cpu-seconds> <grace-ms> -- program args...
//
// The child runs in its own process group (or session, for a terminal). cmguard
// ends that group when the owner asks (SIGTERM), when the owner disappears, or
// when the child itself exits and leaves ordinary descendants behind.
// Descendants that create their own session are outside this group and are not
// reached. This is process hygiene, not a security sandbox.
//
// Control channel (fd 3): "P <pid>\n" at launch, "F <errno>\n" on exec failure,
// "E <wait-status> <peak-rss-bytes> <user-us> <sys-us>\n" at exit.
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/event.h>
#include <sys/ioctl.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

#define CONTROL 3

static void end_group(pid_t pg, int sig) { if (pg > 1) killpg(pg, sig); }

int main(int argc, char **argv) {
    if (argc < 7 || strcmp(argv[5], "--") != 0) return 64;
    pid_t owner = (pid_t)atoi(argv[1]);
    int tty = atoi(argv[2]);
    rlim_t cpu = (rlim_t)atoi(argv[3]);
    long grace = atol(argv[4]);

    signal(SIGTERM, SIG_IGN); signal(SIGINT, SIG_IGN); signal(SIGHUP, SIG_IGN);
    signal(SIGPIPE, SIG_IGN); signal(SIGTTOU, SIG_IGN);
    fcntl(CONTROL, F_SETFD, FD_CLOEXEC);

    int kq = kqueue();
    if (kq < 0) return 71;
    struct kevent reg[4];
    EV_SET(&reg[0], owner, EVFILT_PROC, EV_ADD | EV_ONESHOT, NOTE_EXIT, 0, NULL);
    int owner_gone = kevent(kq, reg, 1, NULL, 0, NULL) < 0 || getppid() != owner;
    if (owner_gone) return 70;
    EV_SET(&reg[0], SIGTERM, EVFILT_SIGNAL, EV_ADD, 0, 0, NULL);
    EV_SET(&reg[1], SIGINT, EVFILT_SIGNAL, EV_ADD, 0, 0, NULL);
    kevent(kq, reg, 2, NULL, 0, NULL);

    int gate[2];
    if (pipe(gate) != 0) return 71;
    fcntl(gate[1], F_SETFD, FD_CLOEXEC);

    pid_t child = fork();
    if (child < 0) return 71;
    if (child == 0) {
        close(gate[0]);
        if (tty) { setsid(); ioctl(0, TIOCSCTTY, 0); } else setpgid(0, 0);
        signal(SIGTERM, SIG_DFL); signal(SIGINT, SIG_DFL); signal(SIGHUP, SIG_DFL);
        signal(SIGPIPE, SIG_DFL); signal(SIGTTOU, SIG_DFL);
        struct rlimit core = {0, 0};
        setrlimit(RLIMIT_CORE, &core);
        if (cpu > 0) { struct rlimit l = {cpu, cpu + 1}; setrlimit(RLIMIT_CPU, &l); }
        execv(argv[6], argv + 6);
        int e = errno;
        (void)!write(gate[1], &e, sizeof e);
        _exit(127);
    }
    close(gate[1]);
    if (!tty) setpgid(child, child);
    int failure = 0;
    ssize_t got = read(gate[0], &failure, sizeof failure);
    close(gate[0]);
    if (got == (ssize_t)sizeof failure) {
        dprintf(CONTROL, "F %d\n", failure);
        waitpid(child, NULL, 0);
        return 127;
    }
    dprintf(CONTROL, "P %d\n", child);
    close(0); close(1); close(2);
    for (int fd = 4; fd < 16; fd++) close(fd == kq ? -1 : fd);

    EV_SET(&reg[0], child, EVFILT_PROC, EV_ADD | EV_ONESHOT, NOTE_EXIT, 0, NULL);
    int watching = kevent(kq, reg, 1, NULL, 0, NULL) == 0;
    int stopping = 0;
    while (watching) {
        struct kevent ev;
        struct timespec wait = {grace / 1000, (grace % 1000) * 1000000};
        int n = kevent(kq, NULL, 0, &ev, 1, stopping == 1 ? &wait : NULL);
        if (n < 0 && errno == EINTR) continue;
        if (n == 0) { end_group(child, SIGKILL); stopping = 2; continue; }
        if (n < 0) break;
        if (ev.filter == EVFILT_PROC && ev.ident == (uintptr_t)child) break;
        if (ev.filter == EVFILT_SIGNAL && ev.ident == SIGINT) { end_group(child, SIGINT); continue; }
        if (!stopping) { end_group(child, SIGTERM); end_group(child, SIGCONT); stopping = 1; }
    }
    int status = 0;
    struct rusage use;
    memset(&use, 0, sizeof use);
    while (wait4(child, &status, 0, &use) < 0 && errno == EINTR) {}
    end_group(child, SIGKILL);
    dprintf(CONTROL, "E %d %ld %lld %lld\n", status, use.ru_maxrss,
            (long long)use.ru_utime.tv_sec * 1000000 + use.ru_utime.tv_usec,
            (long long)use.ru_stime.tv_sec * 1000000 + use.ru_stime.tv_usec);
    return WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
}
