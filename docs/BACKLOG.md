#
 
T
o
r
T
T
Y
-
P
y
t
h
o
n
 
—
 
b
a
c
k
l
o
g
 
(
p
e
n
d
i
n
g
)




C
u
r
r
e
n
t
 
a
n
d
 
f
u
t
u
r
e
 
a
c
t
i
v
i
t
i
e
s
.
 
I
d
 
`
P
<
n
>
`
.
 
A
 
c
o
m
p
l
e
t
e
d
 
a
c
t
i
v
i
t
y
 
l
e
a
v
e
s
 
h
e
r
e
 
a
n
d


g
o
e
s
 
t
o
 
[
H
I
S
T
O
R
Y
.
m
d
]
(
H
I
S
T
O
R
Y
.
m
d
)
;
 
w
h
a
t
 
i
s
 
n
o
t
 
a
n
 
i
t
e
m
 
—
 
a
 
l
i
m
i
t
 
a
c
c
e
p
t
e
d
 
b
y


d
e
c
i
s
i
o
n
,
 
a
 
t
o
o
l
 
a
n
d
 
i
t
s
 
p
i
t
f
a
l
l
s
 
—
 
b
e
l
o
n
g
s
 
t
o
 
[
L
I
M
I
T
A
T
I
O
N
S
.
m
d
]
(
L
I
M
I
T
A
T
I
O
N
S
.
m
d
)


a
n
d
 
[
D
E
B
U
G
.
m
d
]
(
D
E
B
U
G
.
m
d
)
.




P
2
6
 
—
 
D
r
a
w
i
n
g
:
 
`
c
r
.
s
h
o
w
_
g
l
y
p
h
s
`
 
w
i
t
h
 
p
r
e
c
o
m
p
u
t
e
d
 
g
l
y
p
h
s
.
 
*
*
E
x
p
e
r
i
m
e
n
t
,
 
n
o
t
 
a


c
o
m
m
i
t
m
e
n
t
.
*
*
 
I
t
 
i
s
 
t
h
e
 
o
n
l
y
 
p
a
t
h
 
t
h
a
t
 
r
e
a
l
l
y
 
a
t
t
a
c
k
s
 
t
h
e
 
e
m
i
s
s
i
o
n
 
c
o
s
t
:


2
.
4
3
 
→
 
0
.
7
6
 
µ
s
 
(
-
6
9
%
,
 
~
2
4
%
 
o
f
 
t
h
e
 
d
r
a
w
i
n
g
)
.
 
T
h
e
 
p
r
i
c
e
 
i
s
 
l
e
a
v
i
n
g
 
P
a
n
g
o
:
 
n
o
 
f
o
n
t


f
a
l
l
b
a
c
k
,
 
n
o
 
b
o
l
d
 
a
t
t
r
s
 
a
n
d
 
n
o
 
w
i
d
g
e
t
 
r
e
s
o
l
u
t
i
o
n
 
(
t
h
e
 
a
p
p
 
u
s
e
s
 
1
3
0
 
d
p
i
)
.


M
e
a
s
u
r
e
d
:
 
4
4
0
–
9
5
8
 
d
i
f
f
e
r
e
n
t
 
b
y
t
e
s
 
o
u
t
 
o
f
 
5
6
,
0
0
0
 
i
n
 
a
 
c
e
l
l
 
(
~
0
.
8
%
 
o
f
 
t
h
e
 
b
y
t
e
s
)


a
n
d
 
o
p
t
i
m
a
l
 
`
d
y
`
 
e
q
u
a
l
 
t
o
 
P
a
n
g
o
'
s
.
 
T
h
e
 
f
a
i
t
h
f
u
l
 
p
a
t
h
 
(
e
x
t
r
a
c
t
 
t
h
e
 
g
l
y
p
h
s
 
*
f
r
o
m
*


P
a
n
g
o
 
a
n
d
 
c
a
l
l
 
`
s
h
o
w
_
g
l
y
p
h
s
`
)
 
*
*
d
o
e
s
 
n
o
t
 
e
x
i
s
t
 
i
n
 
p
y
g
o
b
j
e
c
t
*
*
:


`
G
l
y
p
h
S
t
r
i
n
g
.
g
l
y
p
h
s
`
 
b
l
o
w
s
 
u
p
 
"
S
t
a
c
k
 
o
v
e
r
f
l
o
w
 
p
r
o
t
e
c
t
i
o
n
"
 
a
n
d
 
r
e
t
u
r
n
s
 
`
[
]
`
.
 
I
f


y
o
u
 
t
r
y
 
i
t
,
 
t
h
e
 
d
r
a
w
i
n
g
 
m
u
s
t
 
c
h
o
o
s
e
 
p
e
r
 
r
u
n
 
(
A
S
C
I
I
 
w
i
t
h
o
u
t
 
`
.
n
o
t
d
e
f
`
 
→
 
c
a
i
r
o
;


o
t
h
e
r
w
i
s
e
 
P
a
n
g
o
)
 
a
n
d
 
t
h
e
 
v
a
l
i
d
a
t
i
o
n
 
i
s
 
p
i
x
e
l
 
c
o
m
p
a
r
i
s
o
n
,
 
n
o
t
 
f
p
s
.




P
3
8
 
—
 
A
l
t
e
r
n
a
t
i
v
e
 
r
u
n
t
i
m
e
:
 
P
y
P
y
 
a
n
d
 
C
y
t
h
o
n
 
o
n
 
t
h
e
 
h
o
t
 
p
a
t
h
.
 
*
*
E
x
p
e
r
i
m
e
n
t
,
 
n
o
t
 
a


c
o
m
m
i
t
m
e
n
t
.
*
*
 
R
e
q
u
e
s
t
:
 
c
a
n
 
t
h
e
 
p
r
o
j
e
c
t
 
b
e
 
m
e
a
s
u
r
e
d
 
u
n
d
e
r
 
P
y
P
y
 
a
n
d
 
u
n
d
e
r
 
C
y
t
h
o
n
?


N
o
t
 
t
h
e
 
w
h
o
l
e
 
a
p
p
:
 
`
g
i
`
 
i
s
 
o
n
l
y
 
i
m
p
o
r
t
e
d
 
i
n
 
`
t
o
r
t
t
y
_
p
y
t
h
o
n
/
g
u
i
.
p
y
`
,
 
b
u
t
 
v
i
e
w
 
a
n
d
 
w
i
n
d
o
w


g
o
 
t
h
r
o
u
g
h
 
i
t
,
 
a
n
d
 
P
y
G
O
b
j
e
c
t
 
d
o
e
s
 
n
o
t
 
r
u
n
 
o
n
 
P
y
P
y
 
(
`
c
p
y
e
x
t
`
 
d
o
e
s
 
n
o
t
 
c
o
v
e
r
 
t
h
e
 
C


A
P
I
 
i
t
 
u
s
e
s
)
 
—
 
t
h
e
 
w
i
n
d
o
w
 
d
o
e
s
 
n
o
t
 
c
o
m
e
 
u
p
.
 
W
h
a
t
 
c
a
n
 
b
e
 
m
e
a
s
u
r
e
d
 
i
s
 
t
h
e
 
p
u
r
e
 
h
o
t


p
a
t
h
 
(
`
p
a
l
e
t
t
e
`
,
 
`
t
e
r
m
`
,
 
`
g
r
a
p
h
i
c
s
`
,
 
`
k
i
t
t
y
_
k
b
d
`
,
 
`
m
o
u
s
e
`
)
:
 
f
e
e
d
 
N
 
M
B
 
i
n
t
o
 
`
T
e
r
m
`


a
n
d
 
c
o
m
p
a
r
e
 
p
a
r
s
e
+
g
r
i
d
 
M
B
/
s
 
w
i
t
h
 
C
P
y
t
h
o
n
,
 
w
h
i
c
h
 
i
s
 
t
h
e
 
r
u
l
e
r
 
o
f
 
t
h
e


[
B
E
N
C
H
M
A
R
K
S
.
m
d
]
(
B
E
N
C
H
M
A
R
K
S
.
m
d
)
.
 
C
y
t
h
o
n
 
i
s
 
v
i
a
b
l
e
 
o
n
 
t
h
e
 
s
a
m
e
 
s
u
b
s
e
t
 
(
n
o
n
e
 
o
f


t
h
o
s
e
 
m
o
d
u
l
e
s
 
i
m
p
o
r
t
s
 
`
g
i
`
)
,
 
a
t
 
t
h
e
 
p
r
i
c
e
 
o
f
 
a
 
b
u
i
l
d
 
s
t
e
p
 
p
e
r
 
P
y
t
h
o
n
 
v
e
r
s
i
o
n
 
i
n


`
i
n
s
t
a
l
l
.
s
h
`
/
p
i
p
x
 
a
n
d
 
o
f
 
t
y
p
i
n
g
 
t
h
e
 
h
o
t
 
l
o
o
p
s
 
—
 
c
o
m
p
i
l
i
n
g
 
w
i
t
h
o
u
t
 
C
 
t
y
p
e
s
 
y
i
e
l
d
s


l
i
t
t
l
e
.
 
I
t
 
f
i
t
s
 
i
n
 
t
h
e
 
s
a
m
e
 
m
e
a
s
u
r
e
m
e
n
t
:
 
m
y
p
y
c
 
(
r
e
q
u
i
r
e
s
 
a
n
n
o
t
a
t
i
n
g
 
t
h
e
 
c
o
d
e
)


a
n
d
 
N
u
i
t
k
a
.
 
T
o
d
a
y
 
`
p
y
p
y
3
`
 
a
n
d
 
`
c
y
t
h
o
n
`
 
a
r
e
 
n
o
t
 
i
n
s
t
a
l
l
e
d
.




P
3
9
 
—
 
S
p
l
i
t
s
:
 
m
o
r
e
 
t
h
a
n
 
o
n
e
 
t
e
r
m
i
n
a
l
 
i
n
 
t
h
e
 
s
a
m
e
 
v
i
e
w
.
 
*
*
F
e
a
t
u
r
e
.
*
*
 
R
e
q
u
e
s
t
:


s
p
l
i
t
 
t
h
e
 
v
i
e
w
 
i
n
t
o
 
s
e
v
e
r
a
l
 
t
e
r
m
i
n
a
l
s
.
 
C
o
s
t
 
r
a
i
s
e
d
 
f
o
r
 
f
r
e
e
 
i
n
 
t
h
e
 
c
o
n
v
e
r
s
a
t
i
o
n


(
2
0
2
6
-
1
1
-
0
1
,
 
X
v
f
b
,
 
f
o
n
t
 
1
3
,
 
t
e
x
t
 
s
c
e
n
e
 
w
i
t
h
 
8
 
c
o
l
o
r
s
)
:
 
p
e
r
 
f
r
a
m
e
 
t
h
e
r
e
 
i
s
 
a


f
i
x
e
d
 
~
0
.
4
 
m
s
 
p
l
u
s
 
~
0
.
5
 
µ
s
 
p
e
r
 
c
e
l
l
 
—
 
6
1
x
1
8
 
g
i
v
e
s
 
0
.
9
9
 
m
s
,
 
3
1
x
1
8
 
g
i
v
e
s
 
0
.
6
8
 
m
s
,


1
6
x
9
 
g
i
v
e
s
 
0
.
4
9
 
m
s
,
 
s
o
 
d
r
a
w
i
n
g
 
N
 
s
p
l
i
t
s
 
i
n
 
t
h
e
 
s
a
m
e
 
w
i
d
g
e
t
 
c
o
s
t
s
 
p
r
a
c
t
i
c
a
l
l
y
 
t
h
e


s
a
m
e
 
a
s
 
t
o
d
a
y
'
s
 
f
u
l
l
 
s
c
r
e
e
n
,
 
a
n
d
 
o
n
e
 
w
i
d
g
e
t
 
p
e
r
 
s
p
l
i
t
 
p
a
y
s
 
t
h
e
 
f
i
x
e
d
 
c
o
s
t
 
o
n
c
e


p
e
r
 
s
p
l
i
t
.
 
M
e
m
o
r
y
 
i
s
 
w
h
a
t
 
r
e
a
l
l
y
 
s
c
a
l
e
s
:
 
9
0
 
K
B
 
p
e
r
 
s
c
r
e
e
n
 
a
n
d
 
*
*
~
5
 
M
B
 
p
e
r


t
e
r
m
i
n
a
l
*
*
 
w
i
t
h
 
`
s
c
r
o
l
l
b
a
c
k
`
 
1
0
0
0
 
(
8
4
 
B
 
p
e
r
 
c
e
l
l
)
.
 
T
h
e
r
e
 
i
s
 
n
o
 
t
h
r
e
a
d
 
i
n
 
t
h
e


p
r
o
j
e
c
t
:
 
e
a
c
h
 
s
p
l
i
t
 
i
s
 
o
n
e
 
m
o
r
e
 
p
t
y
 
s
t
r
e
a
m
 
o
n
 
t
h
e
 
s
a
m
e
 
d
r
a
w
i
n
g
 
t
h
r
e
a
d
 
(
l
i
k
e
 
N


t
a
b
s
 
t
o
d
a
y
,
 
b
u
t
 
w
i
t
h
 
d
r
a
w
 
t
o
g
e
t
h
e
r
)
.
 
W
h
a
t
 
t
o
 
d
e
c
i
d
e
 
a
t
 
e
x
e
c
u
t
i
o
n
 
t
i
m
e
:
 
o
n
e


w
i
d
g
e
t
 
w
i
t
h
 
d
a
m
a
g
e
 
p
e
r
 
r
e
g
i
o
n
 
v
s
.
 
w
i
d
g
e
t
 
p
e
r
 
s
p
l
i
t
,
 
s
h
a
r
e
d
 
l
a
y
o
u
t
 
c
a
c
h
e
 
a
n
d
 
f
o
n
t


m
e
t
r
i
c
s
,
 
b
l
i
n
k
 
o
n
l
y
 
o
n
 
t
h
e
 
v
i
s
i
b
l
e
 
o
n
e
,
 
a
n
d
 
t
h
e
 
p
r
a
c
t
i
c
a
l
 
c
e
i
l
i
n
g
 
o
f
 
s
p
l
i
t
s
 
—


w
h
i
c
h
 
c
o
m
e
s
 
f
r
o
m
 
m
e
m
o
r
y
,
 
n
o
t
 
f
r
o
m
 
t
h
e
 
f
r
a
m
e
.




P
3
0
 
—
 
G
r
a
p
h
i
c
a
l
 
p
o
r
t
a
b
i
l
i
t
y
:
 
r
u
n
n
i
n
g
 
o
n
 
L
i
n
u
x
,
 
W
i
n
d
o
w
s
 
a
n
d
 
m
a
c
O
S
.
 
*
*
O
p
e
n
*
*


(
r
e
v
i
e
w
e
d
 
o
n
 
2
0
2
6
-
1
1
-
0
1
)
:
 
n
e
i
t
h
e
r
 
P
y
t
h
o
n
 
n
o
r
 
c
a
i
r
o
/
P
a
n
g
o
 
a
r
e
 
i
d
e
n
t
i
t
y
 
—
 
t
h
e
y


w
e
r
e
 
a
n
 
i
n
i
t
i
a
l
 
c
h
o
i
c
e
.
 
P
o
i
n
t
s
 
a
t
 
s
t
a
k
e
,
 
o
n
l
y
 
r
e
c
o
r
d
e
d
 
(
t
h
e
y
 
a
r
e
 
n
o
t


r
e
q
u
i
r
e
m
e
n
t
s
)
:
 
t
a
r
g
e
t
 
O
S
,
 
t
a
r
g
e
t
 
f
e
a
t
u
r
e
s
 
(
s
p
l
i
t
s
,
 
a
t
t
e
n
t
i
o
n
 
n
o
t
i
c
e
,
 
C
L
I
)
,


t
h
r
o
u
g
h
p
u
t
/
l
a
t
e
n
c
y
,
 
i
n
s
t
a
l
l
 
f
o
r
m
.
 
T
h
e
 
s
t
u
d
y
,
 
t
h
e
 
b
l
o
c
k
s
 
i
n
 
t
h
e
 
c
o
d
e
 
a
n
d
 
t
h
e
 
c
o
s
t


o
f
 
e
a
c
h
 
r
o
u
t
e
 
(
c
o
n
d
a
,
 
Q
t
,
 
F
F
I
)
 
a
r
e
 
i
n
 
[
P
O
R
T
A
B
I
L
I
T
Y
.
m
d
]
(
P
O
R
T
A
B
I
L
I
T
Y
.
m
d
)
;
 
n
o
n
e
 
o
f


i
t
 
i
s
 
d
e
c
i
d
e
d
.



