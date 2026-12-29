
import sys
m=sys.argv[1]
if m=='startup': print(0)
elif m=='loop':
 acc=0
 for i in range(1,200000001): acc+=i*3-1
 print(acc)
elif m=='fib':
 def fib(n): return n if n<=1 else fib(n-1)+fib(n-2)
 print(fib(35))
elif m=='array':
 a=[0]*1000000
 for r in range(20):
  for i in range(1000000): a[i]=i*37+r
 print(sum(a))
elif m=='hash':
 h=1469598103934665603
 for i in range(100000000): h=(h*1099511628211+i%251)&((1<<64)-1)
 print(h-(1<<64) if h>>63 else h)
elif m=='alloc': print(sum(range(200000)))
elif m=='string':
 s=''
 for i in range(30000): s+='A'
 print(len(s))
elif m=='fileio':
 for i in range(2000):
  open('sementara/bench_io.txt','w').write('vue-lang-benchmark-0123456789')
  open('sementara/bench_io.txt').read()
 print(2000)
