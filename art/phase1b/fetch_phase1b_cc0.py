#!/usr/bin/env python3
"""Baixa assets fotogrametricos gratuitos CC0-1.0 (Poly Haven API, 1K GLTF)
para elevar Guardiao das Raizes e Floresta do Brasil (OS-TVX-004 Fase 1B):
  - Modelos: coastal_cliff_01, coastal_cliff_02, rock_moss_set_01, root_cluster_01,
             shrub_01, grass_medium_01, pachira_aquatica_01
  - Texturas: cliff_side (rocha natural estratificada — zero tijolos!)
"""
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'art/phase1b/cc0'
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {'User-Agent': 'TerraVox-OS-TVX-004/1.0'}


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode('utf-8'))


def download(url, dest: Path):
    if dest.exists() and dest.stat().st_size > 100:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        dest.write_bytes(r.read())


def fetch_gltf_model(asset_id: str):
    files = fetch_json(f'https://api.polyhaven.com/files/{asset_id}')
    gltf_1k = files.get('gltf', {}).get('1k', {}).get('gltf')
    if not gltf_1k:
        print(f'[SKIP] {asset_id}: no 1k gltf')
        return
    ad = OUT / asset_id
    ad.mkdir(parents=True, exist_ok=True)
    main_url = gltf_1k['url']
    download(main_url, ad / Path(main_url).name)
    for rel, info in gltf_1k.get('include', {}).items():
        download(info['url'], ad / rel)
    print(f'[OK] CC0 model {asset_id} -> {ad}')


def fetch_texture(asset_id: str):
    files = fetch_json(f'https://api.polyhaven.com/files/{asset_id}')
    ad = OUT / 'textures' / asset_id
    ad.mkdir(parents=True, exist_ok=True)
    for key in ('Diffuse', 'nor_gl', 'Rough', 'Displacement'):
        node = files.get(key, {}).get('1k', {})
        fmt = node.get('jpg') or node.get('png')
        if fmt and 'url' in fmt:
            download(fmt['url'], ad / Path(fmt['url']).name)
    print(f'[OK] CC0 texture {asset_id} -> {ad}')


if __name__ == '__main__':
    models = [
        'coastal_cliff_01',
        'coastal_cliff_02',
        'rock_moss_set_01',
        'root_cluster_01',
        'shrub_01',
        'grass_medium_01',
        'pachira_aquatica_01',
    ]
    for m in models:
        fetch_gltf_model(m)
    for t in ('cliff_side', 'moss_01'):
        try:
            fetch_texture(t)
        except Exception as e:
            print(f'[WARN] tex {t}: {e}')
    print('[DONE] All Phase 1B CC0 assets ready!')
