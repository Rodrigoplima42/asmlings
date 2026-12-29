; Exercício 46: Chamar o C
;
; Agora o contrário: o programa é em Assembly e usa o printf, do C. Ele se
; anuncia com extern, que quer dizer "este nome vem de fora".
;
; O programa cai dentro do printf. As funções do C contam com uma regra a
; mais: na hora do call, o rsp precisa ser múltiplo de 16. Quem chamou o
; main empurrou 8 bytes, o endereço de volta, então falta empurrar mais 8.
;
; Tire 8 do rsp no começo. No fim, a linha que o devolve já está pronta.
;
; Saída esperada:
;   2 cafés: R$ 13.50

global main
extern printf

section .data
    formato db "%d cafés: R$ %.2f", 10, 0
    preco dq 13.5

section .text
main:
    ; TODO: alinhe a pilha

    mov rdi, formato
    mov rsi, 2
    movsd xmm0, [preco]         ; números com vírgula vão nos xmm
    mov rax, 1                  ; quantos deles foram usados
    call printf

    add rsp, 8
    mov rax, 0
    ret
