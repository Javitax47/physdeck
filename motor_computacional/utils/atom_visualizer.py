# motor_computacional/utils/atom_visualizer.py

import math
import random
from PIL import Image, ImageDraw, ImageFont

from motor_computacional.modules.module_B_nuclear import (
    ELEMENT_DATA, MAGIC_NUMBERS_Z, MAGIC_NUMBERS_N,
)

def get_electron_shell_config(Z: int) -> list:
    """Calcula la configuración de capas de electrones simplificada (2, 8, 18...)."""
    shells = [2, 8, 18, 32, 50, 50]
    config = []
    electrons_left = Z
    for max_in_shell in shells:
        if electrons_left > 0:
            electrons_in_this_shell = min(electrons_left, max_in_shell)
            config.append(electrons_in_this_shell)
            electrons_left -= electrons_in_this_shell
        else:
            break
    return config

def create_schematic_atom_image(Z: int, N: int, output_path: str, size: int = 1024):
    """
    Crea una imagen esquemática 2D de un átomo, mostrando su núcleo y capas de electrones.
    """
    A = Z + N
    bg_color = (10, 10, 20)
    image = Image.new("RGBA", (size, size), bg_color)
    draw = ImageDraw.Draw(image)
    center = (size // 2, size // 2)

    # --- 1. Dibujar el Núcleo ---
    nucleus_radius = min(size / 6, 20 + A**(1/3) * 5)
    draw.ellipse(
        (center[0] - nucleus_radius, center[1] - nucleus_radius,
         center[0] + nucleus_radius, center[1] + nucleus_radius),
        fill=(30, 30, 40), outline=(100, 100, 120), width=2
    )

    # --- 2. Dibujar Protones y Neutrones (sin cambios) ---
    nucleon_radius = max(2, int(nucleus_radius / (A**0.5)))
    positions = set()
    max_attempts_per_nucleon = 100
    for _ in range(Z): # Protones
        for attempt in range(max_attempts_per_nucleon):
            angle = random.uniform(0, 2 * math.pi); r = random.uniform(0, nucleus_radius - nucleon_radius)
            x, y = int(center[0] + r * math.cos(angle)), int(center[1] + r * math.sin(angle))
            if not any(math.sqrt((x - px)**2 + (y - py)**2) < 2 * nucleon_radius for px, py in positions):
                draw.ellipse((x-nucleon_radius, y-nucleon_radius, x+nucleon_radius, y+nucleon_radius), fill=(255, 80, 80))
                positions.add((x,y)); break
    for _ in range(N): # Neutrones
        for attempt in range(max_attempts_per_nucleon):
            angle = random.uniform(0, 2 * math.pi); r = random.uniform(0, nucleus_radius - nucleon_radius)
            x, y = int(center[0] + r * math.cos(angle)), int(center[1] + r * math.sin(angle))
            if not any(math.sqrt((x - px)**2 + (y - py)**2) < 2 * nucleon_radius for px, py in positions):
                draw.ellipse((x-nucleon_radius, y-nucleon_radius, x+nucleon_radius, y+nucleon_radius), fill=(150, 150, 170))
                positions.add((x,y)); break

    # --- 3. Dibujar Capas de Electrones (sin cambios) ---
    electron_config = get_electron_shell_config(Z)
    shell_spacing = (size/2 - nucleus_radius - 50) / len(electron_config) if electron_config else 0
    for i, num_electrons in enumerate(electron_config):
        shell_radius = nucleus_radius + (i + 1) * shell_spacing
        overlay = Image.new("RGBA", image.size, (255, 255, 255, 0)); draw_overlay = ImageDraw.Draw(overlay)
        draw_overlay.ellipse((center[0]-shell_radius, center[1]-shell_radius, center[0]+shell_radius, center[1]+shell_radius), outline=(100, 200, 255, 80), width=max(2, int(shell_spacing / 10)))
        image = Image.alpha_composite(image, overlay)
        text_angle = -math.pi / 4; text_x = int(center[0] + shell_radius * math.cos(text_angle)); text_y = int(center[1] + shell_radius * math.sin(text_angle))
        try: font_small = ImageFont.truetype("DejaVuSans.ttf", size=max(14, int(shell_spacing / 3)))
        except IOError: font_small = ImageFont.load_default()
        draw = ImageDraw.Draw(image)
        draw.text((text_x, text_y), str(num_electrons) + "e-", fill=(200, 220, 255), font=font_small, anchor="mm")

    # --- 4. Etiquetas ---
    sym, elem_name = ELEMENT_DATA.get(Z, ("?", f"Z={Z}"))
    z_magic = Z in MAGIC_NUMBERS_Z
    n_magic = N in MAGIC_NUMBERS_N

    try:
        font_large  = ImageFont.truetype("DejaVuSans-Bold.ttf", size=48)
        font_medium = ImageFont.truetype("DejaVuSans.ttf",      size=26)
        font_small  = ImageFont.truetype("DejaVuSans.ttf",      size=20)
    except IOError:
        font_large = font_medium = font_small = ImageFont.load_default()

    draw.text((size / 2, 24), f"{sym}-{A}", fill="white", font=font_large, anchor="mt")
    draw.text((size / 2, 78), elem_name, fill=(180, 200, 255), font=font_medium, anchor="mt")

    if z_magic and n_magic:
        badge, badge_color = "★ DOBLEMENTE MÁGICO ★", (255, 215, 0)
    elif z_magic:
        badge, badge_color = f"★ Z={Z} MÁGICO", (255, 180, 50)
    elif n_magic:
        badge, badge_color = f"★ N={N} MÁGICO", (50, 220, 255)
    else:
        badge = badge_color = None
    if badge:
        draw.text((size / 2, 112), badge, fill=badge_color, font=font_small, anchor="mt")

    draw.text((center[0], center[1] + nucleus_radius + 14),
              f"Z={Z}  N={N}  A={A}",
              fill=(200, 200, 200), font=font_small, anchor="mt")
    draw.text((size / 2, size - 24),
              f"Config. e-: {'-'.join(map(str, electron_config))}",
              fill="cyan", font=font_small, anchor="ms")

    image.save(output_path, "PNG")


def create_binding_energy_chart(Z: int, N_stable: int, neutrons: list, b_per_a: list,
                                output_path: str, size_px: int = 1200):
    """Binding energy per nucleon vs N curve with magic-number markers."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        BG    = "#0a0a14"
        CARD  = "#111827"
        CURVE = "#60a5fa"
        PEAK  = "#4ade80"
        MAGIC = "#fbbf24"
        IRON  = "#f472b6"
        TEXT  = "#94a3b8"
        WHITE = "white"

        fig, ax = plt.subplots(figsize=(size_px / 110, size_px / 165), facecolor=BG)
        ax.set_facecolor(BG)

        ax.plot(neutrons, b_per_a, color=CURVE, linewidth=2.2, zorder=2)
        ax.fill_between(neutrons, b_per_a, min(b_per_a) * 0.98,
                        alpha=0.12, color=CURVE)

        # Magic neutron number markers in range
        n_min, n_max = min(neutrons), max(neutrons)
        for mn in sorted(MAGIC_NUMBERS_N):
            if n_min <= mn <= n_max:
                ax.axvline(x=mn, color=MAGIC, alpha=0.35, linestyle="--", linewidth=1.1, zorder=1)
                ypos = min(b_per_a) + 0.02 * (max(b_per_a) - min(b_per_a))
                ax.text(mn, ypos, f"N={mn}", color=MAGIC, fontsize=7.5,
                        ha="center", va="bottom", alpha=0.85)

        # Iron peak reference
        ax.axhline(y=8.7935, color=IRON, alpha=0.3, linestyle=":", linewidth=1.2)
        ax.text(n_max, 8.7935, " ⁵⁶Fe pico", color=IRON, fontsize=8,
                ha="right", va="bottom", alpha=0.6)

        # Most stable isotope marker
        if N_stable in neutrons:
            idx = neutrons.index(N_stable)
            bpa_peak = b_per_a[idx]
            ax.scatter([N_stable], [bpa_peak], color=PEAK, s=90, zorder=5)
            ax.annotate(
                f"N={N_stable}\n{bpa_peak:.3f} MeV/u",
                xy=(N_stable, bpa_peak),
                xytext=(N_stable + max(1, (n_max - n_min) * 0.05), bpa_peak + 0.01),
                color=PEAK, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=PEAK, lw=1.2),
            )

        sym, name = ELEMENT_DATA.get(Z, ("?", f"Z={Z}"))
        z_lbl = " [Z MÁGICO]" if Z in MAGIC_NUMBERS_Z else ""
        ax.set_title(f"Curva de Estabilidad Nuclear : {sym} ({name}, Z={Z}){z_lbl}",
                     color=WHITE, fontsize=13, pad=10)
        ax.set_xlabel("Número de Neutrones N", color=TEXT, fontsize=11)
        ax.set_ylabel("Energía de enlace / nucleón  (MeV)", color=TEXT, fontsize=11)
        ax.tick_params(colors=TEXT, labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor("#1e293b")
        ax.grid(True, alpha=0.15, color="#334155")

        fig.tight_layout(pad=1.8)
        fig.savefig(output_path, dpi=size_px / 11, bbox_inches="tight", facecolor=BG)
        plt.close(fig)
        return True
    except Exception as e:
        print(f"ERROR chart B/A: {e}")
        return False