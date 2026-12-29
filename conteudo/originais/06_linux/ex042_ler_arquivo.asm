; Exercício 42: Ler um arquivo até o fim
;
; O programa mostra o conteúdo de recado.txt, como o comando cat. O lugar
; reservado tem só 16 bytes, de propósito: um arquivo pode ser maior que a
; memória, então se lê aos pedaços.
;
; Só que ele lê um pedaço e para. Faça dele um laço. Depois de ler, se
; vieram 0 bytes, o arquivo acabou: salte para .acabou. Depois de escrever,
; volte para .ler.
;
; O arquivo recado.txt:
;   O jantar está na geladeira.
;   Volto depois das dez.
;
; Saída esperada:
;   O jantar está na geladeira.
;   Volto depois das dez.

global _start

section .data
    nome db "recado.txt", 0

section .bss
    pedaco resb 16

section .text
_start:
    mov rax, 2                  ; abrir
    mov rdi, nome
    mov rsi, 0                  ; só para ler
    syscall
    mov rbx, rax                ; o número do arquivo

.ler:
    mov rax, 0                  ; ler
    mov rdi, rbx
    mov rsi, pedaco
    mov rdx, 16
    syscall
    ; TODO: se acabou, saia do laço

    mov rdx, rax                ; só o que foi lido
    mov rax, 1                  ; escrever
    mov rdi, 1
    mov rsi, pedaco
    syscall
    ; TODO: volte para ler mais

.acabou:
    mov rax, 3                  ; fechar
    mov rdi, rbx
    syscall

    mov rax, 60
    mov rdi, 0
    syscall
