
#!/usr/bin/env python3
import subprocess, time, statistics, pathlib, shutil, csv, sys, os, resource
root=pathlib.Path(__file__).resolve().parent.parent
bench=root/'benchmark'; out=bench/'bin'; out.mkdir(exist_ok=True)
(root/'sementara').mkdir(exist_ok=True)
modes=['startup','loop','loopdep','fib','array','hash','alloc','string','fileio']
# build Vue
for m in modes:
    shutil.copy(bench/f'{m}.vu', root/'sementara/v5_masukan.vu')
    elf=root/'sementara/v5_keluaran.elf'
    if elf.exists(): elf.unlink()
    r=subprocess.run(['./bin/vue-elf64-x86_64'],cwd=root,capture_output=True,text=True,timeout=60)
    if r.returncode!=0 or not elf.exists(): print('BUILD FAIL vue',m,r.stdout,r.stderr); continue
    shutil.copy(elf,out/f'vue-{m}'); (out/f'vue-{m}').chmod(0o755)
for name,cmd in [('gccO2',['gcc','-O2']),('gccO3',['gcc','-O3']),('clangO2',['clang','-O2']),('clangO3',['clang','-O3'])]:
    subprocess.run(cmd+['-o',str(out/f'c-{name}'),str(bench/'bench.c')],check=True)
def measure(cmd,reps):
    times=[]; output=None; maxrss=0
    for _ in range(reps):
        t=time.perf_counter(); r=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=300); dt=time.perf_counter()-t
        if r.returncode!=0: return None,r.stdout+r.stderr,0
        times.append(dt); output=r.stdout.strip()
        maxrss=0  # RSS anak kumulatif tidak dipakai; ukur terpisah bila perlu
    return statistics.median(times),output,maxrss
rows=[]
for m in modes:
    reps=30 if m=='startup' else 5
    impls=[('vue',[str(out/f'vue-{m}')]),('gccO2',[str(out/'c-gccO2'),m]),('gccO3',[str(out/'c-gccO3'),m]),('clangO2',[str(out/'c-clangO2'),m]),('clangO3',[str(out/'c-clangO3'),m])]
    if m not in ('loop','hash','fib','array'): impls.append(('python',['python3',str(bench/'bench.py'),m]))
    base=None
    for name,cmd in impls:
        med,output,rss=measure(cmd,reps if name!='python' else 3)
        size=pathlib.Path(cmd[0]).stat().st_size if name!='python' else 0
        rows.append([m,name,reps if name!='python' else 3,med,output,size,rss])
        print(m,name,med,output,size)
with open(bench/'hasil.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['mode','impl','reps','median_sec','output','binary_bytes','child_maxrss_kb']); w.writerows(rows)
