import subprocess,sys,numpy as np
f=sys.argv[1];W,H=72,128
sys.stdout.reconfigure(encoding='utf-8')
raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(np.float32)
y=a.mean((1,2));fps=30
if len(a)==0:
    print(f.split('/')[-1],0,'kare, OKUNAMADI: video yok ya da bozuk (BASARISIZ)'); sys.exit(1)
out=[]
for i in range(1,len(a)-1):
    dp=np.abs(a[i]-a[i-1]).mean(); dn=np.abs(a[i+1]-a[i]).mean(); pn=np.abs(a[i+1]-a[i-1]).mean()
    flick = dp>12 and dn>12 and pn<dp*0.5   # tek karelik araya giren görüntü
    dark = y[i]<0.6*y[i-1] and y[i-1]>15     # ani kararma
    black= y[i]<6 and y[i-1]>15
    if flick or dark or black: out.append((round(i/fps,2),round(y[i-1]),round(y[i]),round(dp),'F' if flick else 'D'))
print(f.split('/')[-1],len(a),'kare, şüpheli:',len(out),out[:15])
