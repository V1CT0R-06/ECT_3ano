
	.eqv read_int, 5
	.eqv print_float, 2
	.eqv exit, 10

	.data
const: .float 2.59375
zero:  .float 0.0

	.text
	.globl main
main:
    l.s $f4, const
    l.s $f6, zero

do:
    li $v0, read_int
    syscall
    mtc1 $v0, $f2
    cvt.s.w $f2, $f2
    mul.s $f12, $f2, $f4

    li $v0, print_float
    syscall

    c.eq.s $f12, $f6
    bc1f do

    li $v0, exit
    syscall
