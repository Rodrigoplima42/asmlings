; Exercício 25: Guardar na memória
;
; Para guardar, os colchetes vão do lado do destino. O problema é que pontos
; é só um endereço, e 10 é só um número: nenhum dos dois diz quantos bytes
; devem mudar.
;
; Diga o tamanho antes dos colchetes. O pontos foi criado com dq, então são
; 8 bytes, e a palavra é qword.
;
; Memória esperada no fim:
;   pontos dq 10
;   vidas dq 3

global _start

section .data
    pontos dq 1000
    vidas  dq 3

section .text
_start:
    mov qword [pontos], 10

fim:
    mov rax, 60
    mov rdi, 0
    syscall
