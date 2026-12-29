; Exercício 13: Ligar e inverter bits
;
; No Linux, a permissão de um arquivo é um número de 3 bits: ler vale 4,
; escrever vale 2 e executar vale 1.
;
; O rbx tem 6, que é ler e escrever. O programa quer garantir que dê para
; escrever. Somar 2 estraga tudo, porque esse bit já estava ligado. O or
; liga um bit sem mexer nos outros, esteja ele como estiver.
;
; O rcx tem 5, que é ler e executar. O xor inverte um bit: use-o para trocar
; só o de executar.
;
; Registradores esperados no fim:
;   rbx = 6
;   rcx = 4

global _start

section .text
_start:
    mov rbx, 6
    add rbx, 2          ; liga o de escrever

    mov rcx, 5
    ; TODO: inverta o de executar

fim:
    mov rax, 60
    mov rdi, 0
    syscall
