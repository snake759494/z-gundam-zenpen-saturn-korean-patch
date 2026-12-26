VOICE='''
.align
voicehook:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r14,@-r15
 sts.l pr,@-r15
 mov.l =0x060155b0,r1
 jsr @r1
 nop
 bsr titlechk
 nop
 mov.l =ESTATE,r9
 mov.l =0x0605a780,r1
 mov.l @r1,r0
 cmp/eq #3,r0
 bf vidle
 mov.l =0x0605a740,r1
 mov.w @r1,r8
 mov.l =0x0605f904,r1
 mov.l @r1,r3
 mov r8,r0
 add #1,r0
 mov.l @r9,r1
 cmp/eq r0,r1
 bt vsame
 mov.l r0,@r9
 mov.l r3,@(4,r9)
 mov #0,r0
 mov.l r0,@(8,r9)
 mov.l =CUR,r1
 mov.l r0,@r1
vsame:
 mov.l @(4,r9),r1
 mov.l r3,@(4,r9)
 mov r3,r2
 sub r1,r2
 mov #60,r1
 cmp/hi r1,r2
 bf vok
 mov #1,r2
vok:
 mov.l @(8,r9),r1
 add r2,r1
 mov.l r1,@(8,r9)
 mov r1,r5
 shll2 r5
 add r1,r5
 shlr2 r5
 mov #31,r1
 cmp/ge r1,r8
 bt vcol
 mov.l =0x06062972,r1 ; 막간에서는 스프라이트 색 오프셋을 그림과 같은 A로
 mov.w @r1,r0
 and #0xbf,r0
 mov.w r0,@r1
vcol:
 mov r8,r4
 add #24,r4
 bsr show
 nop
 mov.l =CUR,r1 ; 자막이 떠 있을 때만 색을 준비
 mov.l @r1,r0
 tst r0,r0
 bt vout
 mov r8,r0
 add #-31,r0
 mov #64,r1
 cmp/hs r1,r0
 bt vcont
 mov.l =0x25c00000+LUT,r1 ; 스테이지: 대화창과 같은 우선순위의 팔레트 색 0x7F8(흰색) 0x7F9(검정)
 mov.l =0x000047f9,r0
 mov.l r0,@r1
 mov.l =0x47f847f9,r0
 mov.l r0,@(4,r1)
 mov.l =0x0604d330+0xff0,r1 ; 게임의 팔레트 사본도 맞춰 두어 전체 전송 때 지워지지 않게
 mov.l =0xffff8000,r0
 mov.l r0,@r1
 mov.l =0x25f00ff0,r0
 bra vout
 mov.l r0,@(16,r9)
vcont:
 mov #4,r1
 mov r8,r0
 add #-95,r0
 cmp/hs r1,r0
 bt vout
 mov.l =0x25c00000+LUT,r1 ; 컨티뉴(95~98): 스프라이트가 팔레트 전용(형식 1)이라 빈 색 0x7D8 0x7D9 사용
 mov.l =0x000007d9,r0
 mov.l r0,@r1
 mov.l =0x07d807d9,r0
 mov.l r0,@(4,r1)
 mov.l =0x25f00fb0,r0
 bra vout
 mov.l r0,@(16,r9)
vidle:
 mov #0,r0
 mov.l r0,@r9
vout:
 lds.l @r15+,pr
 mov.l @r15+,r14
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.pool
.align
; 수직 귀선 인터럽트에서 게임의 팔레트 전송 직전에 불림. 색 메모리는 여기서만 쓴다
; (표시 중에 CPU 가 색 메모리에 접근하면 실기에서 배경에 점 노이즈가 생김)
vbhook:
 mov.l =ESTATE,r3
 mov.l @(16,r3),r2
 tst r2,r2
 bt vbo
 mov.l =0x25f80004,r1
 mov.w @r1,r0
 tst #8,r0
 bt vbo
 mov.l =0xffff8000,r0
 mov.l r0,@r2
 mov #0,r0
 mov.l r0,@(16,r3)
vbo:
 mov.l =0x060140b8,r1
 jmp @r1
 nop
.pool
.align
; 타이틀: 로고 부제 스프라이트(주소 7600, 크기 1F20)를 찾으면 바로 아래에 한글 제목
titlechk:
 mov.l r8,@-r15
 mov.l r9,@-r15
 sts.l pr,@-r15
 mov.l =ESTATE,r9
 mov.l =0x060666c4,r1
 mov.l @r1,r1
 mov.l =0x76001f20,r2
 cmp/eq r2,r1
 bf tno
 mov.l =0x0604694c,r1
 mov.l @r1,r8
 mov #20,r3
tscan:
 mov.l =0xfff,r0
 and r8,r0
 mov.l =0xdf4,r1
 cmp/eq r1,r0
 bt tno
 add #-32,r8
 mov.l @(8,r8),r0
 cmp/eq r2,r0
 bt tyes
 dt r3
 bf tscan
tno:
 mov #0,r0
 mov.l r0,@(12,r9)
 bra tout
 nop
tyes:
 mov.l @(12,r9),r0
 tst r0,r0
 bf tdraw
 mov #1,r0
 mov.l r0,@(12,r9)
 mov.l =TBMP,r1
 mov.l =0x25c7e000,r2
 mov.l =2976,r3
 mov.l =TRMP,r4
texp:
 mov.b @r1+,r5
 extu.b r5,r5
 mov r5,r0
 shlr2 r0
 shlr2 r0
 mov.b @(r0,r4),r6
 shll8 r6
 mov r5,r0
 and #15,r0
 mov.b @(r0,r4),r0
 extu.b r0,r0
 or r0,r6
 mov.w r6,@r2
 dt r3
 bf/s texp
 add #2,r2
tdraw:
 mov.l =CMDT,r5
 mov r8,r1
 add #12,r1
 mov.w @r1+,r0
 mov.w @r1,r1
 add #38,r1
 mov r5,r2
 add #12,r2
 mov.w r0,@r2
 add #2,r2
 mov.w r1,@r2
 mov.l =0x0601f930,r1
 jsr @r1
 mov #0,r4
tout:
 lds.l @r15+,pr
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.pool
CMDT:
.long 0x10000000
.long 0x00a00000
.long 0xfc001f18
.long 0
.long 0
.long 0
.long 0
.long 0
TRMP:
%RAMP%
TBMP:
%BMP%
'''
def src():
    import struct,kimg
    b,r=kimg.title(); L=lambda x:'\n'.join('.long 0x%08x'%v for v in struct.unpack('>%dI'%(len(x)//4),x))
    return VOICE.replace('%RAMP%',L(r)).replace('%BMP%',L(b))
