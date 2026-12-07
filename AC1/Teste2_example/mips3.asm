# typedef struct
# {                       Alignment Size Offset
#    int acc;                 4       4      0
#    char nm;                 1       1      4
#    double grd;              8       8      8
#    unsigned char quest[14]; 1      14     16
#    int cq;                  4       4     32
# } t_kvd;                    8      40

# Mapa de registos:
# nv:  $a0
# pt:  $a1
# th:  $f12
# i:   $t0
# j:   $t1
# sum: $f2

    .data
zero: .double 0.0

    .text
    .globl func3

func3:
    la      $t2,zero
    l.d     $f2,0($t2)     # double sum = 0.0;

    li      $t0,0         # i = 0;

for:
    bge     $t0,$a0,endfor # for (i < nv)

    li      $t1,0         # j = 0;

do:
    addu    $t2,$a1,$t1
    lbu     $t3,16($t2)   # pt->quest[j]

    mtc1    $t3,$f4
    cvt.d.w $f4,$f4       # (double) pt->quest[j]

    add.d   $f2,$f2,$f4   # sum += (double) pt->quest[j];

    addi    $t1,$t1,1     # j++;

    lb      $t3,4($a1)    # pt->nm
    blt     $t1,$t3,do    # while (j < pt->nm);

    addi    $t0,$t0,1     # i++;
    addiu   $a1,$a1,40    # pt++;
    j       for

endfor:
    cvt.d.s $f4,$f12      # (double)th
    div.d   $f0,$f2,$f4   # return (sum / (double)th);

    jr      $ra