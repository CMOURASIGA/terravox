"""Atualiza apenas os renders de estudio da Iara V2 final (nuca coberta e palpebras alertas)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
from render_gate02_studio import render_shots

render_shots('explorer', [
    ('iara_front.jpg', (0.0, -3.0, 1.05), (0.0, 0.0, 0.95), 55),
    ('iara_back.jpg', (0.0, 3.0, 1.08), (0.0, 0.0, 0.96), 55),
    ('iara_profile.jpg', (2.9, -0.35, 1.05), (0.0, 0.0, 0.95), 55),
    ('iara_face_close.jpg', (0.14, -0.78, 1.56), (0.0, -0.02, 1.54), 72),
    ('iara_outfit_close.jpg', (0.48, -1.55, 1.08), (0.02, 0.0, 1.02), 60),
], bg=(0.16, 0.20, 0.19, 1.0))
