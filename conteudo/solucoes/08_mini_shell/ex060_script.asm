; Exercício 60: Mini shell, rodar um script
;
; A última peça. Se o shell for chamado com o nome de um arquivo, os
; comandos devem vir dele, e não do teclado. O resto do programa não muda:
; ele continua lendo da entrada 0.
;
; No começo do _start, faça quatro coisas:
;
;   abra o arquivo cujo nome está em [rsp + 16], só para ler (chamada 2)
;   se o número devolvido for negativo, salte para .sem_arquivo
;   ponha o arquivo no lugar da entrada 0 (chamada 33)
;   guarde 1 em calado, que é um byte, para o convite não aparecer
;
; Argumentos do programa:
;   festa.sh
;
; O arquivo festa.sh:
;   # Escolhe quem leva o bolo
;   echo A lista tem:
;   cat convidados.txt | wc -l
;   sort convidados.txt > ordem.txt
;   echo Leva o bolo:
;   head -n 1 ordem.txt
;   cd /usr
;   pwd
;   sair
;   echo nunca chega aqui
;
; O arquivo convidados.txt:
;   Maria
;   Bruno
;   Clara
;
; Saída esperada:
;   A lista tem:
;   3
;   Leva o bolo:
;   Bruno
;   /usr

global _start

LIMITE equ 1000                 ; quantos bytes cabem em uma linha
MAXIMO equ 50                   ; quantas palavras

section .data
    convite db " $ ", 0
    linha_nova db 10, 0
    palavra_sair db "sair", 0
    nao_achei db ": não encontrei", 10, 0
    abre_codigo db "[código ", 0
    fecha db "]", 10, 0
    caminho db "/bin/"
    depois_da_barra times LIMITE + 1 db 0
    palavra_cd db "cd", 0
    sem_pasta db "cd: não achei a pasta", 10, 0
    sinal_maior db ">", 0
    sinal_cano db "|", 0

section .bss
    linha resb LIMITE + 1
    palavras resq MAXIMO + 1    ; o endereço de cada palavra, e um 0 no fim
    ambiente resq 1             ; onde começam HOME, PATH e as outras
    estado resd 1               ; o que o wait4 conta sobre o filho
    algarismos resb 20
    cano resd 2                 ; as duas pontas: a de ler e a de escrever
    pasta resb LIMITE + 1
    calado resb 1               ; 1 quando os comandos vêm de um arquivo

section .text
_start:
    mov rax, [rsp]                  ; quantas palavras o shell recebeu
    lea rax, [rsp + rax*8 + 16]     ; o ambiente vem depois delas e de um 0
    mov [ambiente], rax
    cmp qword [rsp], 1
    je .outra
    mov rax, 2                      ; abrir
    mov rdi, [rsp + 16]
    mov rsi, 0
    syscall
    cmp rax, 0
    jl .sem_arquivo
    mov rdi, rax
    mov rsi, 0
    mov rax, 33                     ; dup2
    syscall
    mov byte [calado], 1

.outra:
    cmp byte [calado], 1
    je .sem_convite
    call mostrar_convite
.sem_convite:
    call ler_linha
    cmp rax, 0
    jl .acabou
    call separar
    cmp qword [palavras], 0         ; uma linha vazia
    je .outra

    mov rdi, [palavras]
    mov rsi, palavra_sair
    call iguais
    cmp rax, 1
    je .sair
    mov rdi, [palavras]
    mov rsi, palavra_cd
    call iguais
    cmp rax, 1
    je .mudar_de_pasta
    call executar
    jmp .outra

.mudar_de_pasta:
    mov rax, 80                     ; chdir
    mov rdi, [palavras + 8]
    syscall
    cmp rax, 0
    jge .outra
    mov rdi, sem_pasta
    call mostrar
    jmp .outra

.acabou:
    cmp byte [calado], 1
    je .sair
    mov rdi, linha_nova
    call mostrar
.sair:
    mov rax, 60
    mov rdi, 0
    syscall

.sem_arquivo:
    mov rdi, [rsp + 16]
    call mostrar
    mov rdi, nao_achei
    call mostrar
    mov rax, 60
    mov rdi, 1
    syscall

; Mostra o nome da pasta em que o shell está e um $.
mostrar_convite:
    mov rax, 79                     ; getcwd
    mov rdi, pasta
    mov rsi, LIMITE
    syscall
    cmp rax, 0
    jle .so_o_cifrao
    lea rdi, [pasta + rax - 1]      ; o zero no fim do caminho
.volta:
    cmp byte [rdi - 1], '/'
    je .achou
    dec rdi
    jmp .volta
.achou:
    cmp byte [rdi], 0               ; em /, não há nome depois da barra
    jne .mostra
    dec rdi
.mostra:
    call mostrar
.so_o_cifrao:
    mov rdi, convite
    call mostrar
    ret

; Lê uma linha e põe um zero no lugar do Enter. Devolve o tamanho dela, ou -1
; se não há mais nada para ler.
ler_linha:
    push rbx
    mov rbx, 0
.mais:
    mov rax, 0
    mov rdi, 0
    lea rsi, [linha + rbx]
    mov rdx, 1                      ; um byte de cada vez
    syscall
    cmp rax, 1
    jne .acabou
    cmp byte [linha + rbx], 10
    je .pronto
    inc rbx
    cmp rbx, LIMITE
    jl .mais
.pronto:
    mov byte [linha + rbx], 0
    mov rax, rbx
    pop rbx
    ret
.acabou:
    cmp rbx, 0                      ; a última linha pode vir sem o Enter
    jg .pronto
    mov rax, -1
    pop rbx
    ret

; Põe um zero no fim de cada palavra da linha, e o endereço delas em palavras.
separar:
    mov rsi, linha
    mov rcx, 0                      ; quantas já foram
.espacos:
    cmp byte [rsi], ' '
    jne .palavra
    inc rsi
    jmp .espacos
.palavra:
    cmp byte [rsi], 0
    je .pronto
    cmp byte [rsi], '#'             ; daqui em diante, é um comentário
    je .pronto
    cmp rcx, MAXIMO
    je .pronto
    mov [palavras + rcx*8], rsi
    inc rcx
.letras:
    inc rsi
    cmp byte [rsi], 0
    je .pronto
    cmp byte [rsi], ' '
    jne .letras
    mov byte [rsi], 0
    inc rsi
    jmp .espacos
.pronto:
    mov qword [palavras + rcx*8], 0
    ret

; Devolve 1 se os dois textos são iguais, e 0 se não são.
iguais:
    mov al, [rdi]
    cmp al, [rsi]
    jne .nao
    cmp al, 0
    je .sim
    inc rdi
    inc rsi
    jmp iguais
.sim:
    mov rax, 1
    ret
.nao:
    mov rax, 0
    ret

; Cria um processo para o programa pedido e espera ele acabar.
executar:
    mov rax, 57                     ; fork
    syscall
    cmp rax, 0
    je .filho

    mov rdi, rax                    ; o número do filho
    mov rsi, estado
    mov rdx, 0
    mov r10, 0
    mov rax, 61                     ; wait4: espera o filho acabar
    syscall

    mov edi, [estado]
    shr rdi, 8
    and rdi, 0xFF
    cmp rdi, 0
    je .pronto
    call mostrar_codigo
.pronto:
    ret

.filho:
    mov rdi, palavras
    jmp virar_programa

; Troca este processo pelo programa que está na lista do rdi. Nunca volta.
virar_programa:
    mov rbx, rdi
    mov rsi, sinal_cano
    call achar_sinal
    cmp rax, 0
    je .um_so

    ; O filho vira o que vem antes do |, e este processo, o que vem depois.
    mov qword [rax], 0
    lea r12, [rax + 8]
    mov rax, 22                     ; pipe
    mov rdi, cano
    syscall
    mov rax, 57                     ; fork
    syscall
    cmp rax, 0
    je .antes

    mov edi, [cano]                 ; a ponta de ler
    mov rsi, 0                      ; no lugar do teclado
    call ligar
    mov rdi, r12
    jmp virar_programa

.antes:
    mov edi, [cano + 4]             ; a ponta de escrever
    mov rsi, 1                      ; no lugar da tela
    call ligar

.um_so:
    mov rdi, rbx
    call redirecionar
    mov rdi, [rbx]
    call achar_programa
    mov rdi, rax
    mov rsi, rbx
    mov rdx, [ambiente]
    mov rax, 59                     ; execve
    syscall

    ; Se deu certo, este código já não existe mais.
    mov rdi, [rbx]
    call mostrar
    mov rdi, nao_achei
    call mostrar
    mov rax, 60
    mov rdi, 127
    syscall

; Põe o arquivo do rdi no lugar do que está no rsi, e solta o cano.
ligar:
    mov rax, 33                     ; dup2
    syscall
    mov edi, [cano]
    mov rax, 3                      ; fechar
    syscall
    mov edi, [cano + 4]
    mov rax, 3
    syscall
    ret

; Se a lista do rdi tem um >, a saída passa a ir para o arquivo depois dele.
redirecionar:
    mov rsi, sinal_maior
    call achar_sinal
    cmp rax, 0
    je .pronto
    mov qword [rax], 0              ; a lista do programa acaba antes do >

    mov rdi, [rax + 8]              ; o nome do arquivo
    mov rsi, 577                    ; escrever, criar e esvaziar
    mov rdx, 0o644
    mov rax, 2                      ; abrir
    syscall
    mov rdi, rax
    mov rsi, 1
    mov rax, 33                     ; dup2
    syscall
.pronto:
    ret

; Procura o sinal do rsi na lista do rdi. Devolve o lugar dele na lista, ou 0.
achar_sinal:
    push rbx
    push r12
    mov rbx, rdi
    mov r12, rsi
.volta:
    mov rdi, [rbx]
    cmp rdi, 0
    je .nao_tem
    mov rsi, r12
    call iguais
    cmp rax, 1
    je .achou
    add rbx, 8
    jmp .volta
.achou:
    mov rax, rbx
    pop r12
    pop rbx
    ret
.nao_tem:
    mov rax, 0
    pop r12
    pop rbx
    ret

; Devolve o nome do rdi com /bin/ na frente. Se já tem uma barra, não muda.
achar_programa:
    mov rcx, 0
.procura:
    mov al, [rdi + rcx]
    cmp al, '/'
    je .pronto
    inc rcx
    cmp al, 0
    jne .procura

    mov rcx, 0
.copia:
    mov al, [rdi + rcx]
    mov [depois_da_barra + rcx], al
    inc rcx
    cmp al, 0
    jne .copia
    mov rdi, caminho
.pronto:
    mov rax, rdi
    ret

; Mostra o número do rdi como um código de saída.
mostrar_codigo:
    push rdi
    mov rdi, abre_codigo
    call mostrar
    pop rax

    lea rsi, [algarismos + 19]      ; o último byte fica com o zero
    mov rcx, 10
.volta:
    mov rdx, 0
    div rcx
    add dl, '0'
    dec rsi
    mov [rsi], dl
    cmp rax, 0
    jne .volta

    mov rdi, rsi
    call mostrar
    mov rdi, fecha
    call mostrar
    ret

; Escreve na tela o texto que começa no rdi e acaba em um zero.
mostrar:
    mov rdx, 0
.volta:
    cmp byte [rdi + rdx], 0
    je .escrever
    inc rdx
    jmp .volta
.escrever:
    mov rsi, rdi
    mov rax, 1
    mov rdi, 1
    syscall
    ret
