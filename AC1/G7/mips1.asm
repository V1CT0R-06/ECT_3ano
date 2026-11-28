
	.eqv print_int10,1

	.data
str: 	.asciiz "2020 e 2024 sao anos bissextos"

	.text
	.globl main

main:
    la $a0,str
    jal atoi

    move $a0,$v0
    li $v0,print_int10
    syscall

    li $v0,10
    syscall

atoi:
    li $v0,0

while:
    lb $t0,0($a0)
    blt $t0,'0',endw
    bgt $t0,'9',endw

    addiu $t1,$t0,-48
    addiu $a0,$a0,1

    mulu $v0,$v0,10
    addu $v0,$v0,$t1

    j while

endw:
    jr $ra
