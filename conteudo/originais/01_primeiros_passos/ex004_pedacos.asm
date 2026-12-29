; Exercício 4: Pedaços de um registrador
;
; O rbx inteiro tem 64 bits, mas dá para mexer só em um pedaço dele, e cada
; pedaço tem um nome. O menor é o bl, que são os 8 bits do fim. Em
; hexadecimal, 8 bits são sempre 2 algarismos.
;
; O rbx começa com 0x1234. Troque só os dois últimos algarismos por FF. Do
; jeito que está, o resto se perde.
;
; Registradores esperados no fim:
;   rbx = 0x12ff

global _start

section .text
_start:
    mov rbx, 0x1234
    mov rbx, 0xFF

fim:
    mov rax, 60
    mov rdi, 0
    syscall
