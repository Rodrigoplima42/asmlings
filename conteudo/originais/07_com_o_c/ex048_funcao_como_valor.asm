; Exercício 48: Uma função como valor
;
; O nome de uma função é um endereço, e um endereço cabe em um registrador.
; Então dá para passar uma função para outra, e chamá-la com call seguido do
; registrador.
;
; A função para_cada recebe uma lista, a quantidade e uma função do C, e
; deveria chamá-la para cada número. Ela já guardou os três em registradores
; que o C devolve como estavam. Complete o laço: o número que está em [rbx]
; vai no rdi, e a função a chamar está no r13.
;
; O C que usa este arquivo:
;   #include <stdio.h>
;   void para_cada(const long *lista, long quantos, void (*funcao)(long));
;   static void mostrar(long n) { printf("%ld\n", n); }
;   static void dobro(long n) { printf("o dobro de %ld é %ld\n", n, n * 2); }
;   int main(void) {
;       long lista[] = {5, 8, 13};
;       para_cada(lista, 3, mostrar);
;       para_cada(lista, 2, dobro);
;   }
;
; Saída esperada:
;   5
;   8
;   13
;   o dobro de 5 é 10
;   o dobro de 8 é 16

global para_cada

section .text

; Chama a função para cada um dos números da lista.
para_cada:
    push rbx
    push r12
    push r13
    mov rbx, rdi                ; onde está o próximo número
    mov r12, rsi                ; quantos faltam
    mov r13, rdx                ; a função
.volta:
    cmp r12, 0
    je .pronto
    ; TODO: chame a função com o número da vez
    add rbx, 8
    dec r12
    jmp .volta
.pronto:
    pop r13
    pop r12
    pop rbx
    ret
