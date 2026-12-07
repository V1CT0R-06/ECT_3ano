	.eqv MAX_STUDENTS,3
	.eqv SIZE_STUDENT,44
	.eqv print_string,4
	.eqv print_int,1
	.eqv read_int,5
	.eqv read_string,8
	.eqv read_float,6

	.data
	.align 2
st_array: .space 132
str1: .asciiz "Dados do Elemento "

	.text
	.globl main

main:
    addiu $sp,$sp,-4
    sw $ra,0($sp)

    la $a0,st_array
    li $a1,MAX_STUDENTS
    jal read_data

    li $v0,0

    lw $ra,0($sp)
    addiu $sp,$sp,4
    jr $ra

read_data:
    move $t0,$a0
    move $t1,$a1
    li $t2,0

for:
    bge $t2,$t1,endfor

    mul $t3,$t2,SIZE_STUDENT
    addu $t3,$t0,$t3

    la $a0,str1
    li $v0,print_string
    syscall

    move $a0,$t2
    li $v0,print_int
    syscall

    li $v0,read_int
    syscall
    sw $v0,0($t3)

    addiu $a0,$t3,4
    li $a1,17
    li $v0,read_string
    syscall

    addiu $a0,$t3,22
    li $a1,14
    li $v0,read_string
    syscall

    li $v0,read_float
    syscall
    s.s $f0,40($t3)

    addi $t2,$t2,1
    j for

endfor:
    jr $ra