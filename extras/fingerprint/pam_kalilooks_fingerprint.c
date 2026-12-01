/* pam_kalilooks_fingerprint: password OR fingerprint, at the same time.
 *
 * The login screen shows its password box right away while the fingerprint reader listens
 * in the background; whichever comes first wins:
 *   - finger matches          -> PAM_SUCCESS (logged in)
 *   - password typed + Enter  -> the reader stops, the password is stored as PAM_AUTHTOK and
 *                                we return PAM_IGNORE, so the next module (pam_unix in
 *                                common-auth) checks it without asking again
 *   - anything goes wrong with the reader -> it is simply left out; the password box works
 *
 * Why not pam_fprintd (stock) or pam-fprint-grosshack:
 *   - pam_fprintd asks for the finger first and only shows the password box after a timeout.
 *   - grosshack prompts for the password in one thread while the other thread sends
 *     "Place your finger" / "Failed to match" messages. LightDM's conversation is a single
 *     pipe that expects one question and its answer at a time, so a message's reply can be
 *     read as the password (or the other way round) and the login screen hangs.
 *   This module sends exactly one prompt and no other messages while it is waiting.
 *
 * The reader is driven by fprintd's own fprintd-verify, run as a child process (exit 0 on a
 * match; it prints "verify-no-match" for a wrong finger; it waits for a finger as long as
 * needed). It dies with us (PR_SET_PDEATHSIG), so a cancelled login never leaves the reader
 * claimed.
 *
 * Options: max-tries=N   fingers that don't match before the reader stops (default 5)
 *          prompt=TEXT   (no spaces; use _ for a space) default "Password:"
 *          debug         log to the journal (auth facility)
 *
 * Build: gcc -shared -fPIC -O2 -Wall -o pam_kalilooks_fingerprint.so \
 *            pam_kalilooks_fingerprint.c -lpam -lpthread
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <syslog.h>
#include <time.h>
#include <unistd.h>

#include <security/pam_ext.h>
#include <security/pam_modules.h>

#define VERIFY "/usr/bin/fprintd-verify"

struct prompt_state {
    pam_handle_t *pamh;
    const char *text;
    atomic_int done;  /* 1 = answered, 2 = conversation failed */
    char *answer;
};

static int debug;

static void dbg(pam_handle_t *pamh, const char *what, const char *arg)
{
    if (debug)
        pam_syslog(pamh, LOG_DEBUG, "%s%s", what, arg ? arg : "");
}

static void *prompt_thread(void *p)
{
    struct prompt_state *s = p;
    char *resp = NULL;
    pthread_setcanceltype(PTHREAD_CANCEL_DEFERRED, NULL);
    int r = pam_prompt(s->pamh, PAM_PROMPT_ECHO_OFF, &resp, "%s", s->text);
    if (r == PAM_SUCCESS && resp) {
        s->answer = resp;
        atomic_store(&s->done, 1);
    } else {
        free(resp);
        atomic_store(&s->done, 2);
    }
    return NULL;
}

/* start fprintd-verify for user, its output on *out (non-blocking); returns pid or -1 */
static pid_t start_verify(const char *user, int *out)
{
    int fds[2];
    if (pipe2(fds, O_CLOEXEC) != 0)
        return -1;
    pid_t pid = fork();
    if (pid != 0) {
        close(fds[1]);
        if (pid < 0) {
            close(fds[0]);
            return -1;
        }
        fcntl(fds[0], F_SETFL, O_NONBLOCK);
        *out = fds[0];
        return pid;
    }
    /* child: only async-signal-safe calls until exec */
    prctl(PR_SET_PDEATHSIG, SIGTERM);
    int null = open("/dev/null", O_RDWR);
    if (null >= 0) {
        dup2(null, 0);
        dup2(null, 2);
    }
    dup2(fds[1], 1);
#ifdef SYS_close_range
    syscall(SYS_close_range, 3, ~0U, 0);
#else
    for (int fd = 3; fd < 1024; fd++) close(fd);
#endif
    sigset_t none;
    sigemptyset(&none);
    sigprocmask(SIG_SETMASK, &none, NULL);
    execl(VERIFY, VERIFY, user, (char *)NULL);
    _exit(127);
}

static void stop_verify(pid_t pid, int out)
{
    if (out >= 0)
        close(out);
    if (pid <= 0)
        return;
    kill(pid, SIGTERM);
    for (int i = 0; i < 20; i++) {  /* up to 1 s */
        if (waitpid(pid, NULL, WNOHANG) == pid)
            return;
        usleep(50000);
    }
    kill(pid, SIGKILL);
    waitpid(pid, NULL, 0);
}

/* the password box is still open but no longer needed: take it down */
static void end_prompt(pthread_t th, struct prompt_state *s)
{
    if (atomic_load(&s->done) == 0) {
        pthread_cancel(th);
        struct timespec t;
        clock_gettime(CLOCK_REALTIME, &t);
        t.tv_sec += 1;
        if (pthread_timedjoin_np(th, NULL, &t) != 0)
            pthread_detach(th);
    } else {
        pthread_join(th, NULL);
    }
    if (atomic_load(&s->done) == 1 && s->answer) {
        memset(s->answer, 0, strlen(s->answer));
        free(s->answer);
        s->answer = NULL;
    }
}

static int do_auth(pam_handle_t *pamh, int argc, const char **argv)
{
    int max_tries = 5;
    char prompt[128] = "Password:";

    for (int i = 0; i < argc; i++) {
        if (!strcmp(argv[i], "debug"))
            debug = 1;
        else if (!strncmp(argv[i], "max-tries=", 10))
            max_tries = atoi(argv[i] + 10);
        else if (!strncmp(argv[i], "prompt=", 7)) {
            snprintf(prompt, sizeof prompt, "%s", argv[i] + 7);
            for (char *c = prompt; *c; c++)
                if (*c == '_')
                    *c = ' ';
        }
    }
    if (max_tries < 1)
        max_tries = 1;

    const char *user = NULL;
    if (pam_get_user(pamh, &user, NULL) != PAM_SUCCESS || !user || !*user)
        return PAM_IGNORE;

    const void *rhost = NULL;
    if (pam_get_item(pamh, PAM_RHOST, &rhost) == PAM_SUCCESS && rhost &&
        *(const char *)rhost && strcmp((const char *)rhost, "localhost") != 0)
        return PAM_IGNORE;  /* remote login: no reader */

    if (access(VERIFY, X_OK) != 0)
        return PAM_IGNORE;

    struct prompt_state s = { .pamh = pamh, .text = prompt };
    pthread_t th;
    if (pthread_create(&th, NULL, prompt_thread, &s) != 0)
        return PAM_IGNORE;

    int tries = 0, out = -1;
    char log[512] = "";
    size_t loglen = 0;
    pid_t child = start_verify(user, &out);
    int reader_on = child > 0;
    dbg(pamh, reader_on ? "reader listening" : "reader failed to start", NULL);

    for (;;) {
        int d = atomic_load(&s.done);
        if (d != 0) {  /* password typed (1) or conversation failed (2) */
            if (reader_on)
                stop_verify(child, out);
            pthread_join(th, NULL);
            if (d == 1) {
                pam_set_item(pamh, PAM_AUTHTOK, s.answer);
                memset(s.answer, 0, strlen(s.answer));
                free(s.answer);
            }
            dbg(pamh, d == 1 ? "password entered" : "conversation failed", NULL);
            return PAM_IGNORE;
        }
        if (reader_on) {
            int status;
            pid_t r = waitpid(child, &status, WNOHANG);
            char buf[256];
            ssize_t n;
            while ((n = read(out, buf, sizeof buf)) > 0) {
                size_t room = sizeof log - 1 - loglen;
                size_t k = (size_t)n < room ? (size_t)n : room;
                memcpy(log + loglen, buf, k);
                loglen += k;
                log[loglen] = 0;
            }
            if (r == child) {
                int code = WIFEXITED(status) ? WEXITSTATUS(status) : -1;
                close(out);
                out = -1;
                if (code == 0) {  /* finger matched */
                    end_prompt(th, &s);
                    dbg(pamh, "fingerprint matched", NULL);
                    return PAM_SUCCESS;
                }
                /* a finger that didn't match: listen again (up to max-tries). Anything
                 * else (no reader, no saved finger, reader busy): leave the reader alone. */
                int nomatch = strstr(log, "verify-no-match") != NULL;
                dbg(pamh, "fprintd-verify: ", loglen ? log : "(no output)");
                loglen = 0;
                log[0] = 0;
                if (nomatch && ++tries < max_tries) {
                    child = start_verify(user, &out);
                    reader_on = child > 0;
                } else {
                    reader_on = 0;
                    dbg(pamh, "reader stopped", NULL);
                }
            } else if (r < 0 && errno == ECHILD) {
                close(out);
                out = -1;
                reader_on = 0;
            }
        }
        usleep(50000);
    }
}

PAM_EXTERN int pam_sm_authenticate(pam_handle_t *pamh, int flags, int argc, const char **argv)
{
    (void)flags;
    /* we reap fprintd-verify ourselves: make sure children aren't auto-reaped meanwhile */
    struct sigaction dfl = { .sa_handler = SIG_DFL }, old;
    sigemptyset(&dfl.sa_mask);
    int saved = sigaction(SIGCHLD, &dfl, &old) == 0;
    int r = do_auth(pamh, argc, argv);
    if (saved)
        sigaction(SIGCHLD, &old, NULL);
    return r;
}

PAM_EXTERN int pam_sm_setcred(pam_handle_t *pamh, int flags, int argc, const char **argv)
{
    (void)pamh; (void)flags; (void)argc; (void)argv;
    return PAM_SUCCESS;
}
