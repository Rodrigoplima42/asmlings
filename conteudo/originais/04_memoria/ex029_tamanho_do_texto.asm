; Exercício 29: Onde o texto acaba
;
; Um jeito comum de marcar o fim de um texto é pôr um byte zero depois dele.
; Para saber o tamanho, anda-se byte por byte até achar o zero.
;
; O rbx conta quantos já passaram. A comparação está pronta. Complete o
; laço: se achou o zero, vá para o fim; se não, some 1 ao rbx e volte.
;
; Registradores esperados no fim:
;   rbx = 8

global _start

section .data
    texto db "Assembly", 0

section .text
_start:
    mov rbx, 0
.volta:
    cmp byte [texto + rbx], 0
    ; TODO: decida se acabou ou se continua

fim:
    mov rax, 60
    mov rdi, 0
    syscall
