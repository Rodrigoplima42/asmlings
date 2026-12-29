; Exercício 8: Multiplicar
;
; São 12 caixas com 30 ovos cada. O total deveria ficar no rbx.
;
; Há duas instruções para multiplicar. O mul é o antigo, e só trabalha com o
; rax. O imul é o que se usa no dia a dia, e se escreve como o add: destino
; e origem. Troque uma pela outra.
;
; Registradores esperados no fim:
;   rbx = 360

global _start

section .text
_start:
    mov rbx, 12         ; as caixas
    mov rcx, 30         ; os ovos em cada uma
    imul rbx, rcx

fim:
    mov rax, 60
    mov rdi, 0
    syscall
