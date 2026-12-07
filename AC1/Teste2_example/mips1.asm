# Mapa de registos:
# fl:  $s0
# k:   $s1
# av:  $s2
# i:   $s3
# res: $v0

    .eqv SIZE,15
    .text
    .globl func1

func1:
    addiu $sp,$sp,-20
    sw    $ra,0($sp)
    sw    $s0,4($sp)
    sw    $s1,8($sp)
    sw    $s2,12($sp)
    sw    $s3,16($sp)

    move  $s0,$a0
    move  $s1,$a1
    move  $s2,$a2

if:
    blt   $s1,2,else        # if ((k >= 2) &&
    bgt   $s1,SIZE,else     #     (k <= SIZE))

    li    $s3,2            # i = 2;

do:
    addu  $t0,$s2,$s3      # &av[i]
    lb    $a0,0($t0)       # av[i]
    jal   toi              # toi(av[i])

    sll   $t0,$s3,2        # i * 4
    addu  $t0,$s0,$t0      # &fl[i]
    sw    $v0,0($t0)       # fl[i] = toi(av[i]);

    addi  $s3,$s3,1        # i++;
    blt   $s3,$s1,do       # while (i < k);

    move  $a0,$s0
    move  $a1,$s1
    jal   avz              # res = avz(fl,k);
    j     endif

else:
    li    $v0,-1           # res = -1;

endif:
    lw    $ra,0($sp)
    lw    $s0,4($sp)
    lw    $s1,8($sp)
    lw    $s2,12($sp)
    lw    $s3,16($sp)
    addiu $sp,$sp,20

    jr    $ra              # return res;
    
toi:
    addi $v0,$a0,-48
    jr   $ra

avz:
    li   $v0,0
    jr   $ra