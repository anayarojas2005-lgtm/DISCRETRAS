# ╔══════════════════════════════════════════════════════╗
# ║   CRIBA DE ERATÓSTENES — SIMULADOR DEFINITIVO        ║
# ║   Animación HD + MP4 + Sonido + Espiral Ulam         ║
# ╚══════════════════════════════════════════════════════╝

!pip install imageio[ffmpeg] matplotlib numpy Pillow -q

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import hsv_to_rgb
import imageio.v2 as imageio
import io
from PIL import Image as PILImage
from IPython.display import Image, display, HTML, Audio
import math

# ── Parámetros globales ────────────────────────────────
SIZE = (1280, 720)   # HD
FPS  = 8
N    = 100           # Números a cribrar

# ══════════════════════════════════════════════════════
# 1. CRIBA DE ERATÓSTENES — Algoritmo
# ══════════════════════════════════════════════════════
def sieve_steps(n):
    is_p = [True]*(n+1); is_p[0]=is_p[1]=False
    steps=[]; eliminated=set()
    for p in range(2, int(n**0.5)+1):
        if is_p[p]:
            new_e=[]
            for m in range(p*p, n+1, p):
                if is_p[m]: is_p[m]=False; eliminated.add(m); new_e.append(m)
            steps.append({'prime':p,'eliminated':set(eliminated),'new':set(new_e)})
    return steps, [i for i in range(2,n+1) if is_p[i]]

steps, PRIMES = sieve_steps(N)

# ══════════════════════════════════════════════════════
# 2. RENDER FRAME HELPER — tamaño fijo garantizado
# ══════════════════════════════════════════════════════
def to_frame(fig):
    buf=io.BytesIO()
    fig.savefig(buf,format='png',dpi=100,bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    img=imageio.imread(buf)
    return np.array(PILImage.fromarray(img).resize(SIZE,PILImage.LANCZOS))

# ══════════════════════════════════════════════════════
# 3A. ANIMACIÓN GRILLA (con animaciones suaves)
# ══════════════════════════════════════════════════════
def make_grid_frame(eliminated, prime=None, new_set=None, title="",
                    alpha_map=None):
    COLS=10; rows=math.ceil((N-1)/COLS)
    fig,ax=plt.subplots(figsize=(14,rows*1.2+2))
    ax.set_xlim(0,COLS); ax.set_ylim(0,rows+0.5)
    ax.axis('off'); fig.patch.set_facecolor('#0d0d1a')
    ax.set_facecolor('#0d0d1a')

    for num in range(2,N+1):
        col=(num-2)%COLS; row=rows-1-(num-2)//COLS
        a=alpha_map.get(num,1.0) if alpha_map else 1.0
        if num==prime:
            color='#f39c12'
        elif new_set and num in new_set:
            color='#e74c3c'
        elif num in eliminated:
            color='#c0392b'
        elif num in PRIMES:
            # Rainbow primes!
            h=(PRIMES.index(num)/len(PRIMES)); color=hsv_to_rgb([h,0.8,0.9])
        else:
            color='#2c3e50'

        rect=FancyBboxPatch((col+0.04,row+0.04),0.87,0.87,
                             boxstyle="round,pad=0.04",
                             facecolor=color,edgecolor='#ffffff22',
                             linewidth=0.5,alpha=a)
        ax.add_patch(rect)
        ax.text(col+0.475,row+0.475,str(num),
                ha='center',va='center',
                fontsize=max(7,min(12,70//COLS)),
                fontweight='bold',color='white',alpha=a)

    ax.set_title(title,fontsize=13,color='white',fontweight='bold',pad=8)
    legend=[mpatches.Patch(color=hsv_to_rgb([0.3,0.8,0.9]),label='Primo ✓'),
            mpatches.Patch(color='#e74c3c',label='Compuesto ✗'),
            mpatches.Patch(color='#f39c12',label='Primo actual'),
            mpatches.Patch(color='#2c3e50',label='Sin cribar')]
    ax.legend(handles=legend,loc='upper right',facecolor='#1a1a2e',
              labelcolor='white',fontsize=8,framealpha=0.9)
    return to_frame(fig)

# ══════════════════════════════════════════════════════
# 3B. ESPIRAL DE ULAM
# ══════════════════════════════════════════════════════
def make_ulam_frame(sz=31):
    n=sz*sz
    is_p=[True]*(n+1); is_p[0]=is_p[1]=False
    for i in range(2,int(n**0.5)+1):
        if is_p[i]:
            for j in range(i*i,n+1,i): is_p[j]=False

    grid=np.zeros((sz,sz,3))
    x=y=sz//2; coords={1:(x,y)}
    d=[(1,0),(0,-1),(-1,0),(0,1)]; di=0; steps_=1; turned=0; num=2
    while num<=n:
        for _ in range(steps_):
            if num>n: break
            x+=d[di][0]; y+=d[di][1]; coords[num]=(x,y); num+=1
        di=(di+1)%4; turned+=1
        if turned%2==0: steps_+=1

    for i in range(2,n+1):
        cx,cy=coords[i]
        if 0<=cy<sz and 0<=cx<sz:
            if is_p[i]:
                h=(i%360)/360.0
                grid[cy,cx]=hsv_to_rgb([h,0.9,1.0])
            else:
                grid[cy,cx]=[0.08,0.08,0.12]

    fig,ax=plt.subplots(figsize=(8,8))
    ax.imshow(grid,interpolation='nearest')
    ax.set_title(f'Espiral de Ulam — {sz}×{sz}',color='white',fontsize=14)
    ax.axis('off'); fig.patch.set_facecolor('#0d0d1a')
    return to_frame(fig)

# ══════════════════════════════════════════════════════
# 3C. GALAXIA DE PRIMOS
# ══════════════════════════════════════════════════════
def make_galaxy_frame(n=500):
    is_p=[True]*(n+1); is_p[0]=is_p[1]=False
    for i in range(2,int(n**0.5)+1):
        if is_p[i]:
            for j in range(i*i,n+1,i): is_p[j]=False

    fig,ax=plt.subplots(figsize=(8,8))
    fig.patch.set_facecolor('#030308'); ax.set_facecolor('#030308')

    # All numbers (gray)
    for num in range(2,n+1):
        angle=num*7*np.pi/180; r=np.sqrt(num/n)*10
        ax.plot(r*np.cos(angle),r*np.sin(angle),'.',
                color='gray',markersize=1,alpha=0.3)

    # Primes (colored)
    for num in range(2,n+1):
        if is_p[num]:
            angle=num*7*np.pi/180; r=np.sqrt(num/n)*10
            h=(num*23%360)/360; c=hsv_to_rgb([h,0.9,1.0])
            ax.plot(r*np.cos(angle),r*np.sin(angle),'.',
                    color=c,markersize=3,alpha=0.9)

    ax.set_xlim(-11,11); ax.set_ylim(-11,11); ax.axis('off')
    ax.set_title(f'Galaxia de Primos (hasta {n})',
                 color='white',fontsize=14,pad=10)
    return to_frame(fig)

# ══════════════════════════════════════════════════════
# 4. GENERAR FRAMES — Criba animada con transiciones
# ══════════════════════════════════════════════════════
print("🎬 Generando frames de la criba...")
frames = []

# Frame intro
frames.append(make_grid_frame(set(),
    title=f"Criba de Eratóstenes — Números del 2 al {N}"))

# Frames de cada paso
for step in steps:
    p=step['prime']; prev_e=step['eliminated']-step['new']
    # a) Mostrar primo actual
    frames.append(make_grid_frame(prev_e,prime=p,
        title=f"Primo actual: {p} → eliminando sus múltiplos..."))
    # b) Transición suave (2 frames intermedios)
    for frac in [0.5, 1.0]:
        new_partial={x for i,x in enumerate(sorted(step['new']))
                     if i<max(1,int(len(step['new'])*frac))}
        frames.append(make_grid_frame(prev_e|new_partial,prime=p,
            new_set=new_partial,
            title=f"Tachando múltiplos de {p}... ({len(prev_e|new_partial)} eliminados)"))
    # c) Estado completo tras el paso
    frames.append(make_grid_frame(step['eliminated'],
        title=f"✓ Múltiplos de {p} eliminados | Total: {len(step['eliminated'])} compuestos"))

# Frame final criba
frames.append(make_grid_frame(
    set(i for i in range(2,N+1) if i not in PRIMES),
    title=f"🎉 Criba completa! {len(PRIMES)} primos en [2,{N}]: {PRIMES[:10]}..."))

# Espiral de Ulam (5 frames)
print("🌀 Generando Espiral de Ulam...")
ulam=make_ulam_frame(31)
for _ in range(5): frames.append(ulam)

# Galaxia de primos (5 frames)
print("🌌 Generando Galaxia de Primos...")
gal=make_galaxy_frame(500)
for _ in range(5): frames.append(gal)

print(f"✅ {len(frames)} frames generados")

# ══════════════════════════════════════════════════════
# 5. EXPORTAR GIF HD
# ══════════════════════════════════════════════════════
print("💾 Guardando GIF HD...")
imageio.mimsave('primos_HD.gif', frames, fps=FPS, loop=0)
display(Image(filename='primos_HD.gif'))
print("✅ GIF guardado: primos_HD.gif")

# ══════════════════════════════════════════════════════
# 6. EXPORTAR MP4
# ══════════════════════════════════════════════════════
print("🎥 Guardando MP4...")
with imageio.get_writer('primos.mp4', fps=FPS,
                         codec='libx264',
                         quality=8) as writer:
    for f in frames:
        writer.append_data(f)
print("✅ Video guardado: primos.mp4")

# ══════════════════════════════════════════════════════
# 7. SONIDO — Tono por número primo (beep scipy)
# ══════════════════════════════════════════════════════
try:
    from scipy.io.wavfile import write as wav_write
    sr=22050; beeps=[]
    for p in PRIMES[:20]:
        freq=200+p*8  # frecuencia basada en el primo
        t=np.linspace(0,0.15,int(sr*0.15))
        wave=(np.sin(2*np.pi*freq*t)*0.3*np.exp(-t*15)).astype(np.float32)
        silence=np.zeros(int(sr*0.05),dtype=np.float32)
        beeps.extend(wave); beeps.extend(silence)
    audio=np.array(beeps)
    wav_write('primos_sound.wav',sr,audio)
    display(Audio('primos_sound.wav'))
    print("🔊 Audio generado: primos_sound.wav")
except ImportError:
    print("⚠️ scipy no disponible — instala con: !pip install scipy")

# ══════════════════════════════════════════════════════
# 8. INTERFAZ INTERACTIVA (ipywidgets)
# ══════════════════════════════════════════════════════
try:
    import ipywidgets as widgets
    from IPython.display import clear_output

    out=widgets.Output()
    n_slider=widgets.IntSlider(value=50,min=10,max=200,step=5,
                                description='Hasta N:')
    mode_dd=widgets.Dropdown(options=['Grilla','Espiral Ulam','Galaxia'],
                              value='Grilla',description='Modo:')
    btn=widgets.Button(description='▶ Generar',button_style='success')

    def on_click(_):
        with out:
            clear_output(wait=True)
            n=n_slider.value; mode=mode_dd.value
            if mode=='Grilla':
                st,pr=sieve_steps(n)
                elim=st[-1]['eliminated'] if st else set()
                f=make_grid_frame(elim,title=f"Primos hasta {n}: {pr}")
                fig2,ax2=plt.subplots(figsize=(14,math.ceil((n-1)/10)*1.2+2))
                ax2.imshow(f); ax2.axis('off')
                plt.tight_layout(); plt.show()
            elif mode=='Espiral Ulam':
                sz=int(np.sqrt(n))|1  # odd number
                f=make_ulam_frame(max(11,sz))
                fig2,ax2=plt.subplots(figsize=(6,6))
                ax2.imshow(f); ax2.axis('off'); plt.show()
            else:
                f=make_galaxy_frame(n)
                fig2,ax2=plt.subplots(figsize=(6,6))
                ax2.imshow(f); ax2.axis('off'); plt.show()

    btn.on_click(on_click)
    display(widgets.VBox([
        widgets.HBox([n_slider,mode_dd,btn]),
        out
    ]))
except ImportError:
    print("⚠️ ipywidgets no disponible en este entorno")
