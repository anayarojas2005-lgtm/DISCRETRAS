# ╔══════════════════════════════════════════════════════╗
# ║   CRIBA DE ERATÓSTENES — SIMULADOR DEFINITIVO        ║
# ║   Animación HD + MP4 + Sonido + Espiral Ulam         ║
# ║   ✅ CON SELECCIÓN DE TIPO DE GRÁFICO               ║
# ╚══════════════════════════════════════════════════════╝

!pip install imageio[ffmpeg] matplotlib numpy Pillow ipywidgets -q

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import hsv_to_rgb
import imageio.v2 as imageio
import io
from PIL import Image as PILImage
from IPython.display import Image, display, HTML, Audio, FileLink, clear_output
import math
import os
import ipywidgets as widgets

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
                    alpha_map=None, n_val=N):
    COLS=10; rows=math.ceil((n_val-1)/COLS)
    fig,ax=plt.subplots(figsize=(14,rows*1.2+2))
    ax.set_xlim(0,COLS); ax.set_ylim(0,rows+0.5)
    ax.axis('off'); fig.patch.set_facecolor('#0d0d1a')
    ax.set_facecolor('#0d0d1a')
    
    steps_temp, primes_temp = sieve_steps(n_val)

    for num in range(2,n_val+1):
        col=(num-2)%COLS; row=rows-1-(num-2)//COLS
        a=alpha_map.get(num,1.0) if alpha_map else 1.0
        if num==prime:
            color='#f39c12'
        elif new_set and num in new_set:
            color='#e74c3c'
        elif num in eliminated:
            color='#c0392b'
        elif num in primes_temp:
            # Rainbow primes!
            h=(primes_temp.index(num)/len(primes_temp)); color=hsv_to_rgb([h,0.8,0.9])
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
# 4. GENERAR FRAMES — Según tipo seleccionado
# ══════════════════════════════════════════════════════
def generate_grid_animation(n_val):
    """Genera animación de GRILLA"""
    print("🎬 Generando frames de la Grilla...")
    frames = []
    steps, PRIMES = sieve_steps(n_val)
    
    # Frame intro
    frames.append(make_grid_frame(set(),
        title=f"Criba de Eratóstenes — Números del 2 al {n_val}",
        n_val=n_val))

    # Frames de cada paso
    for step in steps:
        p=step['prime']; prev_e=step['eliminated']-step['new']
        # a) Mostrar primo actual
        frames.append(make_grid_frame(prev_e,prime=p,
            title=f"Primo actual: {p} → eliminando sus múltiplos...",
            n_val=n_val))
        # b) Transición suave (2 frames intermedios)
        for frac in [0.5, 1.0]:
            new_partial={x for i,x in enumerate(sorted(step['new']))
                         if i<max(1,int(len(step['new'])*frac))}
            frames.append(make_grid_frame(prev_e|new_partial,prime=p,
                new_set=new_partial,
                title=f"Tachando múltiplos de {p}... ({len(prev_e|new_partial)} eliminados)",
                n_val=n_val))
        # c) Estado completo tras el paso
        frames.append(make_grid_frame(step['eliminated'],
            title=f"✓ Múltiplos de {p} eliminados | Total: {len(step['eliminated'])} compuestos",
            n_val=n_val))

    # Frame final grilla
    frames.append(make_grid_frame(
        set(i for i in range(2,n_val+1) if i not in PRIMES),
        title=f"🎉 Criba completa! {len(PRIMES)} primos en [2,{n_val}]: {PRIMES[:10]}...",
        n_val=n_val))

    print(f"✅ {len(frames)} frames generados para Grilla")
    return frames

def generate_ulam_animation(n_val):
    """Genera animación de ESPIRAL DE ULAM"""
    print("🌀 Generando Espiral de Ulam...")
    frames = []
    sz = int(np.sqrt(n_val)) | 1  # Make it odd
    ulam = make_ulam_frame(max(11, sz))
    for _ in range(15):  # 15 frames para que dure más
        frames.append(ulam)
    print(f"✅ {len(frames)} frames generados para Espiral de Ulam")
    return frames

def generate_galaxy_animation(n_val):
    """Genera animación de GALAXIA DE PRIMOS"""
    print("🌌 Generando Galaxia de Primos...")
    frames = []
    gal = make_galaxy_frame(n_val)
    for _ in range(15):  # 15 frames para que dure más
        frames.append(gal)
    print(f"✅ {len(frames)} frames generados para Galaxia de Primos")
    return frames

# ══════════════════════════════════════════════════════
# 5. GENERAR SONIDO
# ══════════════════════════════════════════════════════
def generate_sound(n_val):
    """Genera sonido para los primos"""
    try:
        from scipy.io.wavfile import write as wav_write
        steps, PRIMES = sieve_steps(n_val)
        sr=22050; beeps=[]
        for p in PRIMES[:min(20, len(PRIMES))]:
            freq=200+p*8
            t=np.linspace(0,0.15,int(sr*0.15))
            wave=(np.sin(2*np.pi*freq*t)*0.3*np.exp(-t*15)).astype(np.float32)
            silence=np.zeros(int(sr*0.05),dtype=np.float32)
            beeps.extend(wave); beeps.extend(silence)
        audio=np.array(beeps)
        wav_write('primos_sound.wav',sr,audio)
        print("🔊 Audio generado: primos_sound.wav")
        return True
    except ImportError:
        print("⚠️ scipy no disponible — instala con: !pip install scipy")
        return False

# ══════════════════════════════════════════════════════
# 6. EXPORTAR ARCHIVOS
# ══════════════════════════════════════════════════════
def export_files(frames, animation_type, n_val):
    """Exporta GIF y MP4"""
    filename_base = f"primos_{animation_type}_{n_val}"
    
    # GIF
    print(f"💾 Guardando GIF...")
    gif_name = f"{filename_base}.gif"
    imageio.mimsave(gif_name, frames, fps=FPS, loop=0)
    print(f"✅ GIF guardado: {gif_name}")
    
    # MP4
    print(f"🎥 Guardando MP4...")
    mp4_name = f"{filename_base}.mp4"
    with imageio.get_writer(mp4_name, fps=FPS, codec='libx264', quality=8) as writer:
        for f in frames:
            writer.append_data(f)
    print(f"✅ Video guardado: {mp4_name}")
    
    return gif_name, mp4_name

# ══════════════════════════════════════════════════════
# 7. INTERFAZ PRINCIPAL — SELECCIONAR TIPO
# ══════════════════════════════════════════════════════

display(HTML("""
<div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); 
            padding: 25px; border-radius: 10px; color: white; font-family: Arial; text-align: center;">
    <h1 style="color: #f39c12; margin: 0;">🎬 CRIBA DE ERATÓSTENES</h1>
    <p style="color: #bdc3c7; margin: 10px 0;">Selecciona el tipo de visualización que deseas generar</p>
</div>
"""))

# Output para mostrar mensajes
output_status = widgets.Output()

# Controles
animation_type = widgets.RadioButtons(
    options=['Grilla Animada', 'Espiral de Ulam', 'Galaxia de Primos'],
    value='Grilla Animada',
    description='Tipo:',
    style={'description_width': '120px'},
    layout=widgets.Layout(width='300px')
)

n_slider = widgets.IntSlider(
    value=100,
    min=20,
    max=300,
    step=10,
    description='Hasta N:',
    style={'description_width': '120px'},
    layout=widgets.Layout(width='300px')
)

generate_sound_checkbox = widgets.Checkbox(
    value=True,
    description='✓ Generar sonido',
    layout=widgets.Layout(width='300px')
)

btn_generate = widgets.Button(
    description='▶ GENERAR VIDEO',
    button_style='success',
    tooltip='Generar video del tipo seleccionado',
    layout=widgets.Layout(width='300px', height='40px')
)

# Manejador del botón
def on_generate_clicked(_):
    output_status.clear_output(wait=True)
    with output_status:
        try:
            anim_type = animation_type.value
            n_val = n_slider.value
            
            print(f"\n{'='*60}")
            print(f"🎯 Generando: {anim_type} (hasta {n_val})")
            print(f"{'='*60}\n")
            
            # Seleccionar generador según tipo
            if anim_type == 'Grilla Animada':
                frames = generate_grid_animation(n_val)
            elif anim_type == 'Espiral de Ulam':
                frames = generate_ulam_animation(n_val)
            else:  # Galaxia de Primos
                frames = generate_galaxy_animation(n_val)
            
            # Generar sonido si está seleccionado
            if generate_sound_checkbox.value:
                generate_sound(n_val)
            
            # Exportar
            gif_name, mp4_name = export_files(frames, anim_type.replace(' ', '_'), n_val)
            
            print(f"\n{'='*60}")
            print(f"✅ ¡LISTO! Archivos generados:")
            print(f"{'='*60}")
            print(f"📽️  {mp4_name}")
            print(f"🎬 {gif_name}")
            if generate_sound_checkbox.value:
                print(f"🔊 primos_sound.wav")
            print(f"{'='*60}\n")
            
            # Mostrar enlaces de descarga
            display(HTML("""
            <div style="background: #0d0d1a; padding: 15px; border-radius: 8px; margin-top: 20px;">
                <h3 style="color: #2ecc71;">📥 DESCARGA TUS ARCHIVOS</h3>
                <p style="color: #bdc3c7;">Haz clic derecho en los archivos de abajo y selecciona "Descargar"</p>
            </div>
            """))
            
            # Mostrar archivos generados
            if os.path.exists(mp4_name):
                display(FileLink(mp4_name, result_html_prefix='📽️ Descargar: '))
            if os.path.exists(gif_name):
                display(FileLink(gif_name, result_html_prefix='🎬 Descargar: '))
            if os.path.exists('primos_sound.wav') and generate_sound_checkbox.value:
                display(FileLink('primos_sound.wav', result_html_prefix='🔊 Descargar: '))
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()

btn_generate.on_click(on_generate_clicked)

# Panel de controles
control_panel = widgets.VBox([
    widgets.HTML("<h3 style='color: white;'>⚙️ OPCIONES</h3>"),
    animation_type,
    n_slider,
    generate_sound_checkbox,
    btn_generate
], layout=widgets.Layout(
    border='2px solid #f39c12',
    padding='20px',
    border_radius='8px',
    background='#1a1a2e'
))

# Mostrar interfaz
display(control_panel)
display(output_status)

print("\n✅ Interfaz lista. Selecciona tus opciones y haz clic en 'GENERAR VIDEO'")
