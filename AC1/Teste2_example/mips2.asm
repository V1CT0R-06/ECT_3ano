# Mapa de registos:
# a:  $a0
# t:  $f12
# n:  $a1
# lg: $f2
# g:  $f4
# s:  $f6
# k:  $t0

    .data
k1: .float -1.2
k2: .float 3.7
k3: .float 0.6

    .text
    .globl func2

func2:
    la      $t1,k1
    l.s     $f2,0($t1)      # lg = -1.2;

    la      $t1,k2
    l.s     $f4,0($t1)      # g = 3.7;

    la      $t1,k3
    l.s     $f6,0($t1)      # s = 0.6;

    li      $t0,0           # k = 0;

for:
    bge     $t0,$a1,endfor  # for (k < n)

while:
    sub.s   $f8,$f4,$f2
    c.lt.s  $f12,$f8
    bc1f    endwhile        # while ((g-lg) > t)

    mov.s   $f2,$f4        # lg = g;

    sll     $t1,$t0,2
    addu    $t1,$a0,$t1
    l.s     $f8,0($t1)     # a[k]

    add.s   $f4,$f4,$f8
    div.s   $f4,$f4,$f12   # g = (g+a[k])/t;

    j       while

endwhile:
    add.s   $f6,$f6,$f4    # s = s + g;

    sll     $t1,$t0,2
    addu    $t1,$a0,$t1
    s.s     $f4,0($t1)     # a[k] = g;

    addi    $t0,$t0,1      # k++;
    j       for

endfor:
    mtc1    $a1,$f8
    cvt.s.w $f8,$f8       # (float) n
    div.s   $f0,$f6,$f8   # return s/(float)n;

    jr      $ra