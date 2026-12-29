; Exercício 43: Gravar um arquivo
;
; Para gravar, usa-se a mesma chamada de abrir, com outro modo. Cada modo é
; um bit, e eles se juntam com o or, que no NASM também se escreve | entre
; dois números.
;
; Com ESCREVER sozinho, o arquivo já precisa existir. Junte os três modos,
; para que ele seja criado se não existir, e esvaziado se já existir.
;
; O arquivo lista.txt no fim:
;   pão
;   leite

global _start

ESCREVER equ 1
CRIAR    equ 64
ESVAZIAR equ 512

section .data
    nome db "lista.txt", 0
    itens db "pão", 10, "leite", 10
    tamanho equ $ - itens

section .text
_start:
    mov rax, 2                  ; abrir
    mov rdi, nome
    mov rsi, ESCREVER | CRIAR | ESVAZIAR
    mov rdx, 0o644              ; quem pode ler e escrever
    syscall
    mov rbx, rax

    mov rax, 1                  ; escrever
    mov rdi, rbx
    mov rsi, itens
    mov rdx, tamanho
    syscall

    mov rax, 3                  ; fechar
    mov rdi, rbx
    syscall

    mov rax, 60
    mov rdi, 0
    syscall
