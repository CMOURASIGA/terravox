#!/usr/bin/env python3
"""Downloads curated 1K Poly Haven CC0-1.0 PBR textures & rock/tree models for Phase 2
(Mexico, Egypt, Japan). 100% free, CC0-1.0 public domain (commercial-compatible).
"""
import json
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'cc0'
TEX_DIR = OUT / 'textures'
MOD_DIR = OUT / 'models'
TEX_DIR.mkdir(parents=True, exist_ok=True)
MOD_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {'User-Agent': 'TerraVox-Phase2-CC0/2.0'}

TEXTURES = [
    # Mexico (Ref 06): mossy carved sandstone, terracotta red tiles, ceremonial cobblestone
    'mossy_sandstone',
    'red_sandstone_tiles',
    'cobblestone_02',
    # Egypt (Ref 07): wind-rippled desert sand, large Egyptian sandstone blocks, weathered sandstone
    'coast_sand_01',
    'large_sandstone_blocks_01',
    'old_sandstone_02',
    # Japan (Ref 08): Japanese stone walls, hinoki cedar planks, cedar bark, mossy rock
    'japanese_stone_wall',
    'japanese_cedar_planks',
    'japanese_cedar_bark',
    'mossy_rock',
]

MODELS = [
    # Real photogrammetric desert/canyon rock formations & mountain pine conifer (Japan backdrop!)
    'coast_land_rocks_02',
    'fir_tree_01',
]


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode('utf-8'))


def download(url, dst: Path):
    if dst.exists() and dst.stat().st_size > 1000:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=45) as r:
        dst.write_bytes(r.read())


def download_texture(slug: str):
    files = fetch_json(f'https://api.polyhaven.com/files/{slug}')
    tdir = TEX_DIR / slug
    tdir.mkdir(parents=True, exist_ok=True)
    for key in ('Diffuse', 'nor_gl', 'Rough'):
        node = files.get(key, {}).get('1k', {})
        entry = node.get('jpg') or node.get('png')
        if not entry:
            continue
        url = entry['url']
        fname = url.split('/')[-1]
        download(url, tdir / fname)
    print(f'[CC0-TEX] {slug} ready ({len(list(tdir.iterdir()))} maps)')


def download_model(slug: str):
    files = fetch_json(f'https://api.polyhaven.com/files/{slug}')
    gltf_node = files.get('gltf', {}).get('1k', {}).get('gltf')
    if not gltf_node:
        print(f'[WARN] No 1k gltf for {slug}')
        return
    mdir = MOD_DIR / slug
    mdir.mkdir(parents=True, exist_ok=True)
    main_url = gltf_node['url']
    download(main_url, mdir / main_url.split('/')[-1])
    for rel_path, info in (gltf_node.get('include') or {}).items():
        download(info['url'], mdir / rel_path)
    print(f'[CC0-MOD] {slug} ready')


def main():
    for t in TEXTURES:
        download_texture(t)
    for m in MODELS:
        download_model(m)
    print('[PHASE2-CC0] All curated Poly Haven CC0-1.0 assets downloaded cleanly!')


if __name__ == '__main__':
    main()
