; Exercício 37: Variáveis de uma função
;
; Quando os registradores não bastam, uma função pode reservar um lugar na
; pilha só para ela. Basta diminuir o rsp: sub rsp, 16 abre espaço para dois
; números de 8 bytes, em [rsp] e em [rsp + 8].
;
; A função calcula (a + b) * (a - b) e guarda as duas partes ali. Só que ela
; não devolve o lugar no fim. O ret pega um dos números como se fosse o
; endereço de volta, e o programa se perde.
;
; Devolva o lugar antes do ret.
;
; Registradores esperados no fim:
;   rbx = 84

global _start

section .text
_start:
    mov rdi, 10
    mov rsi, 4
    call conta
    mov rbx, rax

fim:
    mov rax, 60
    mov rdi, 0
    syscall

; Devolve (a + b) * (a - b).
conta:
    sub rsp, 16

    mov [rsp], rdi
    add [rsp], rsi          ; a + b

    mov [rsp + 8], rdi
    sub [rsp + 8], rsi      ; a - b

    mov rax, [rsp]
    imul rax, [rsp + 8]
    ; TODO: devolva o lugar
    ret
