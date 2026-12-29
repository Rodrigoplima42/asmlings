/*
 * Roda o programa do aluno passo a passo, como um depurador faria, e conta o que viu.
 *
 * Uso: vigia <relatório> <modo> <segundos> <texto> <fim> <entradas> <memória> <programa> [argumentos]
 *
 *   modo      "rodar", ou "passos" para anotar cada instrução
 *   texto     inicio-fim, em hexadecimal: onde está o código que o aluno escreveu (pode ser uma lista)
 *   fim       o endereço do rótulo "fim", onde os registradores são lidos, ou 0
 *   entradas  por onde o código do aluno começa, para o modo "passos"
 *   memória   endereço:tamanho, o que ler ao chegar no fim
 *
 * As listas são separadas por vírgula, e "-" é uma lista vazia. O relatório é um texto com uma
 * informação por linha, lido pelo src/executor.py.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <linux/audit.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <signal.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/ptrace.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <sys/uio.h>
#include <sys/user.h>
#include <sys/wait.h>
#include <unistd.h>

enum { MAX_FAIXAS = 32, MAX_PROCESSOS = 40, MAX_PASSOS = 20000, PILHA_LIDA = 64 };

typedef struct {
    uint64_t inicio, fim;
} Faixa;

typedef struct {
    uint64_t endereco;
    uint8_t original;
    bool posta;
} Parada;

typedef struct {
    pid_t pid;
    bool outro_programa; /* já trocou o código do aluno pelo de outro programa, com o execve */
} Processo;

static FILE *relatorio;
static Faixa texto[MAX_FAIXAS], memoria[MAX_FAIXAS];
static uint64_t entradas[MAX_FAIXAS];
static int n_texto, n_memoria, n_entradas;
static Processo processos[MAX_PROCESSOS];
static int n_processos;
static volatile sig_atomic_t acabou_o_tempo;

/* As chamadas ao Linux que os exercícios usam. Um número errado no rax pode virar qualquer outra, e
   algumas fazem estrago: a 62, por exemplo, encerra programas. */
static const int CONHECIDAS[] = {
    SYS_read, SYS_write, SYS_open, SYS_openat, SYS_close, SYS_lseek, SYS_mmap, SYS_munmap, SYS_brk,
    SYS_pipe, SYS_pipe2, SYS_dup, SYS_dup2, SYS_getpid, SYS_getppid, SYS_fork, SYS_vfork, SYS_execve,
    SYS_exit, SYS_exit_group, SYS_wait4, SYS_getcwd, SYS_chdir, SYS_time, SYS_nanosleep, SYS_unlink,
    SYS_mkdir, SYS_stat, SYS_fstat, SYS_getdents64, SYS_getrandom,
};
enum { N_CONHECIDAS = sizeof CONHECIDAS / sizeof CONHECIDAS[0] };

static void desistir(const char *motivo) {
    fprintf(stderr, "vigia: %s: %s\n", motivo, strerror(errno));
    exit(70);
}

static int ler_faixas(char *lista, Faixa *faixas, char separador, bool tamanho) {
    int n = 0;
    if (strcmp(lista, "-") == 0) return 0;
    for (char *item = strtok(lista, ","); item && n < MAX_FAIXAS; item = strtok(NULL, ",")) {
        char *meio = strchr(item, separador);
        if (!meio) desistir("lista inválida");
        faixas[n].inicio = strtoull(item, NULL, 16);
        faixas[n].fim = strtoull(meio + 1, NULL, 16);
        if (tamanho) faixas[n].fim += faixas[n].inicio;
        n++;
    }
    return n;
}

static bool no_texto(uint64_t endereco) {
    for (int i = 0; i < n_texto; i++) {
        if (endereco >= texto[i].inicio && endereco < texto[i].fim) return true;
    }
    return false;
}

/* As chamadas fora da lista param o programa para o vigia decidir. As outras correm sem demora. */
static void filtrar_chamadas(void) {
    struct sock_filter filtro[N_CONHECIDAS + 6];
    int n = 0;
    filtro[n++] = (struct sock_filter)BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, arch));
    filtro[n++] = (struct sock_filter)BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_X86_64, 1, 0);
    filtro[n++] = (struct sock_filter)BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_TRACE);
    filtro[n++] = (struct sock_filter)BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr));
    for (int i = 0; i < N_CONHECIDAS; i++) {
        filtro[n++] = (struct sock_filter)BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, (uint32_t)CONHECIDAS[i], (uint8_t)(N_CONHECIDAS - i), 0);
    }
    filtro[n++] = (struct sock_filter)BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_TRACE);
    filtro[n++] = (struct sock_filter)BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW);
    struct sock_fprog programa = {(unsigned short)n, filtro};
    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) || prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &programa)) {
        desistir("não consegui filtrar as chamadas");
    }
}

static void filho(char **argumentos) {
    struct rlimit arquivo = {10 << 20, 10 << 20}, nada = {0, 0}, enderecos = {4ull << 30, 4ull << 30};
    setrlimit(RLIMIT_FSIZE, &arquivo);
    setrlimit(RLIMIT_CORE, &nada);
    setrlimit(RLIMIT_AS, &enderecos);
    if (ptrace(PTRACE_TRACEME, 0, 0, 0)) desistir("não consegui acompanhar o programa");
    raise(SIGSTOP); /* espera o vigia ligar as opções dele */
    filtrar_chamadas();
    execv(argumentos[0], argumentos);
    desistir("não consegui rodar o programa");
}

static uint64_t ler_palavra(pid_t pid, uint64_t endereco, bool *deu) {
    uint64_t valor = 0;
    struct iovec aqui = {&valor, sizeof valor}, la = {(void *)endereco, sizeof valor};
    bool leu = process_vm_readv(pid, &aqui, 1, &la, 1, 0) == sizeof valor;
    if (deu) *deu = leu;
    return valor;
}

static uint8_t trocar_byte(pid_t pid, uint64_t endereco, uint8_t novo) {
    errno = 0;
    long palavra = ptrace(PTRACE_PEEKTEXT, pid, endereco, 0);
    if (errno) return 0;
    uint8_t antigo = (uint8_t)palavra;
    ptrace(PTRACE_POKETEXT, pid, endereco, (palavra & ~0xffL) | novo);
    return antigo;
}

static void parar_em(pid_t pid, Parada *parada, uint64_t endereco) {
    parada->endereco = endereco;
    parada->original = trocar_byte(pid, endereco, 0xcc);
    parada->posta = true;
}

static void tirar(pid_t pid, Parada *parada) {
    if (parada->posta) trocar_byte(pid, parada->endereco, parada->original);
    parada->posta = false;
}

static void anotar_registradores(const struct user_regs_struct *r) {
    fprintf(relatorio,
            "registradores rax=%llx rbx=%llx rcx=%llx rdx=%llx rsi=%llx rdi=%llx rbp=%llx rsp=%llx r8=%llx "
            "r9=%llx r10=%llx r11=%llx r12=%llx r13=%llx r14=%llx r15=%llx rip=%llx eflags=%llx\n",
            r->rax, r->rbx, r->rcx, r->rdx, r->rsi, r->rdi, r->rbp, r->rsp, r->r8, r->r9, r->r10, r->r11,
            r->r12, r->r13, r->r14, r->r15, r->rip, r->eflags);
}

/* Os endereços do código do aluno que estão na pilha: o primeiro costuma ser o de quem chamou. */
static void anotar_pilha(pid_t pid, uint64_t rsp) {
    fprintf(relatorio, "pilha");
    for (int i = 0; i < PILHA_LIDA; i++) {
        bool deu;
        uint64_t valor = ler_palavra(pid, rsp + 8 * (uint64_t)i, &deu);
        if (deu && no_texto(valor)) fprintf(relatorio, " %lx", valor);
    }
    fprintf(relatorio, "\n");
}

static void anotar_fim(pid_t pid, struct user_regs_struct *r) {
    fprintf(relatorio, "chegou\n");
    anotar_registradores(r);
    for (int i = 0; i < n_memoria; i++) {
        fprintf(relatorio, "memoria %lx ", memoria[i].inicio);
        for (uint64_t e = memoria[i].inicio; e < memoria[i].fim; e++) {
            uint8_t byte = 0;
            struct iovec aqui = {&byte, 1}, la = {(void *)e, 1};
            if (process_vm_readv(pid, &aqui, 1, &la, 1, 0) != 1) break;
            fprintf(relatorio, "%02x", byte);
        }
        fprintf(relatorio, "\n");
    }
}

static Processo *achar(pid_t pid) {
    for (int i = 0; i < n_processos; i++) {
        if (processos[i].pid == pid) return &processos[i];
    }
    if (n_processos == MAX_PROCESSOS) return NULL;
    processos[n_processos] = (Processo){.pid = pid};
    return &processos[n_processos++];
}

static void encerrar(void) {
    fclose(relatorio);
    for (int i = 0; i < n_processos; i++) {
        /* Quem já acabou tem -1 aqui, e kill(-1) encerraria todos os programas do usuário. */
        if (processos[i].pid > 0) kill(processos[i].pid, SIGKILL);
    }
    exit(0);
}

static void tempo(int sinal) {
    (void)sinal;
    acabou_o_tempo = 1;
}

/* No modo "passos", anota só os registradores que mudaram desde a instrução anterior. */
static void anotar_passo(const struct user_regs_struct *r) {
    static struct user_regs_struct antes;
    static bool primeiro = true;
#define MUDOU(nome) if (primeiro || r->nome != antes.nome) fprintf(relatorio, " " #nome "=%llx", (unsigned long long)r->nome)
    fprintf(relatorio, "passo %llx", r->rip);
    MUDOU(rax); MUDOU(rbx); MUDOU(rcx); MUDOU(rdx); MUDOU(rsi); MUDOU(rdi); MUDOU(rbp); MUDOU(rsp);
    MUDOU(r8); MUDOU(r9); MUDOU(r10); MUDOU(r11); MUDOU(r12); MUDOU(r13); MUDOU(r14); MUDOU(r15);
    fprintf(relatorio, " eflags=%llx\n", r->eflags);
#undef MUDOU
    antes = *r;
    primeiro = false;
}

int main(int argc, char **argv) {
    if (argc < 9) {
        fprintf(stderr, "vigia: faltam argumentos; veja o começo do lib/vigia.c\n");
        return 70;
    }
    relatorio = fopen(argv[1], "we");
    if (!relatorio) desistir("não consegui criar o relatório");
    bool passos = strcmp(argv[2], "passos") == 0;
    double segundos = atof(argv[3]);
    n_texto = ler_faixas(argv[4], texto, '-', false);
    uint64_t fim = strtoull(argv[5], NULL, 16);
    if (strcmp(argv[6], "-") != 0) {
        for (char *item = strtok(argv[6], ","); item && n_entradas < MAX_FAIXAS; item = strtok(NULL, ",")) {
            entradas[n_entradas++] = strtoull(item, NULL, 16);
        }
    }
    n_memoria = ler_faixas(argv[7], memoria, ':', true);

    pid_t aluno = fork();
    if (aluno == 0) filho(argv + 8);
    if (aluno < 0) desistir("fork");
    achar(aluno);

    int estado;
    if (waitpid(aluno, &estado, 0) != aluno || !WIFSTOPPED(estado)) desistir("o programa não começou");
    long opcoes = PTRACE_O_EXITKILL | PTRACE_O_TRACEEXEC | PTRACE_O_TRACEFORK | PTRACE_O_TRACEVFORK | PTRACE_O_TRACECLONE |
                  PTRACE_O_TRACESECCOMP;
    if (ptrace(PTRACE_SETOPTIONS, aluno, 0, opcoes)) desistir("não consegui acompanhar o programa");

    struct sigaction ao_tocar = {.sa_handler = tempo};
    sigaction(SIGALRM, &ao_tocar, NULL);
    struct itimerval limite = {.it_value = {(time_t)segundos, (suseconds_t)((segundos - (long)segundos) * 1e6)}};
    setitimer(ITIMER_REAL, &limite, NULL);

    Parada no_fim = {0}, saida[MAX_FAIXAS + 1] = {0};
    int n_saida = 0, n_passos = 0;
    bool comecou = false, dentro = false; /* dentro: o processador está no código do aluno */
    ptrace(PTRACE_CONT, aluno, 0, 0);

    for (;;) {
        pid_t pid = waitpid(-1, &estado, __WALL);
        if (pid < 0) {
            if (errno == ECHILD) break;
            if (errno != EINTR) desistir("waitpid");
            if (!acabou_o_tempo) continue;
            /* Onde ele estava quando o tempo acabou? Em geral, no meio do laço que não termina. */
            kill(aluno, SIGSTOP);
            while (waitpid(aluno, &estado, __WALL) == aluno && WIFSTOPPED(estado) && WSTOPSIG(estado) != SIGSTOP) {
                ptrace(PTRACE_CONT, aluno, 0, 0);
            }
            struct user_regs_struct r;
            fprintf(relatorio, "tempo\n");
            if (ptrace(PTRACE_GETREGS, aluno, 0, &r) == 0) {
                anotar_registradores(&r);
                anotar_pilha(aluno, r.rsp);
            }
            encerrar();
        }
        Processo *processo = achar(pid);
        if (!processo) {
            fprintf(relatorio, "processos\n");
            encerrar();
        }
        if (WIFEXITED(estado) || WIFSIGNALED(estado)) {
            if (pid == aluno) {
                if (WIFEXITED(estado)) fprintf(relatorio, "codigo %d\n", WEXITSTATUS(estado));
                else fprintf(relatorio, "sinal %d 0 0\n", WTERMSIG(estado));
                if (passos) encerrar();
            }
            processo->pid = -1;
            continue;
        }

        int sinal = WSTOPSIG(estado), evento = estado >> 16, repassar = 0;
        bool do_aluno = !processo->outro_programa;
        struct user_regs_struct r;
        if (ptrace(PTRACE_GETREGS, pid, 0, &r)) continue;

        if (evento == PTRACE_EVENT_EXEC) {
            if (pid == aluno && !comecou) {
                comecou = true;
                if (fim && !passos) parar_em(pid, &no_fim, fim);
                if (passos) {
                    dentro = no_texto(r.rip);
                    /* Se já começa no código do aluno, o próximo SIGTRAP chega antes da primeira instrução. */
                    for (int i = 0; !dentro && i < n_entradas; i++) parar_em(pid, &saida[n_saida++], entradas[i]);
                }
            } else {
                processo->outro_programa = true;
                if (pid == aluno && passos) encerrar();
            }
        } else if (evento == PTRACE_EVENT_SECCOMP) {
            /* O instante é o da chamada, com o número ainda no orig_rax. */
            if (comecou && do_aluno && no_texto(r.rip - 1)) {
                r.rip -= 2;
                /* cd 80 é o int 0x80, o jeito antigo, de 32 bits, de chamar o Linux. */
                bool antigo = (ler_palavra(pid, r.rip, NULL) & 0xffff) == 0x80cd;
                fprintf(relatorio, "%s %lld\n", antigo ? "int80" : "chamada", (long long)r.orig_rax);
                anotar_registradores(&r);
                encerrar();
            }
        } else if (evento) {
            /* fork: o filho aparece sozinho no próximo waitpid. */
        } else if (sinal == SIGSTOP && !comecou) {
            /* o começo de tudo */
        } else if (sinal == SIGSTOP && pid != aluno) {
            /* o começo de um processo criado com fork */
        } else if (sinal == SIGTRAP && do_aluno && no_fim.endereco && r.rip - 1 == no_fim.endereco) {
            if (pid == aluno && no_fim.posta) {
                r.rip--;
                anotar_fim(pid, &r);
            } else {
                r.rip--;
            }
            trocar_byte(pid, no_fim.endereco, no_fim.original);
            if (pid == aluno) no_fim.posta = false;
            ptrace(PTRACE_SETREGS, pid, 0, &r);
        } else if (sinal == SIGTRAP && passos && pid == aluno && !dentro && n_saida) {
            for (int i = 0; i < n_saida; i++) {
                if (r.rip - 1 == saida[i].endereco) dentro = true;
            }
            if (dentro) {
                for (int i = 0; i < n_saida; i++) tirar(pid, &saida[i]);
                n_saida = 0;
                r.rip--;
                ptrace(PTRACE_SETREGS, pid, 0, &r);
                anotar_passo(&r);
            }
        } else if (sinal == SIGTRAP && passos && pid == aluno && dentro && !no_texto(r.rip)) {
            /* Saiu para uma função do C ou voltou para quem chamou: corre até a volta, sem anotar. */
            anotar_passo(&r);
            bool deu;
            uint64_t volta = ler_palavra(pid, r.rsp, &deu);
            for (int i = 0; i < n_entradas; i++) parar_em(pid, &saida[n_saida++], entradas[i]);
            if (deu && no_texto(volta)) {
                bool repetida = false;
                for (int i = 0; i < n_saida; i++) repetida |= saida[i].endereco == volta;
                if (!repetida) parar_em(pid, &saida[n_saida++], volta);
            }
            dentro = false;
        } else if (sinal == SIGTRAP && passos && pid == aluno && dentro) {
            anotar_passo(&r);
            if (++n_passos == MAX_PASSOS) {
                fprintf(relatorio, "muitos\n");
                encerrar();
            }
        } else if (do_aluno && (sinal == SIGSEGV || sinal == SIGFPE || sinal == SIGILL || sinal == SIGBUS || sinal == SIGTRAP)) {
            siginfo_t info = {0};
            ptrace(PTRACE_GETSIGINFO, pid, 0, &info);
            fprintf(relatorio, "sinal %d %d %lx\n", sinal, info.si_code, (unsigned long)info.si_addr);
            anotar_registradores(&r);
            anotar_pilha(pid, r.rsp);
            encerrar();
        } else {
            repassar = sinal;
        }
        ptrace(passos && pid == aluno && dentro ? PTRACE_SINGLESTEP : PTRACE_CONT, pid, 0, repassar);
    }
    fclose(relatorio);
    return 0;
}
