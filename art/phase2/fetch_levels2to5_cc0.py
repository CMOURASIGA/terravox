#!/usr/bin/env python3
"""Fundacao Modular (Niveis 2-5): baixa texturas PBR 1K e modelos 1K CC0-1.0 da Poly Haven
(dominio publico, uso comercial livre, sem custo) para os 16 territorios dos Niveis 2 a 5.
Reaproveita o mesmo cache local de `fetch_phase2_cc0.py` (art/phase2/cc0/).
"""
from concurrent.futures import ThreadPoolExecutor

from fetch_phase2_cc0 import download_model, download_texture

TEXTURES = [
    # Andes / Peru / Canada / Russia / Noruega (neve, granito, trilhas)
    'snow_02', 'snow_04', 'rocky_terrain_02', 'rock_face', 'rocky_trail', 'stacked_stone_wall',
    'sparse_grass', 'rock_wall_10', 'forest_ground_04',
    # Oceano
    'coral_gravel', 'seaworn_stone_tiles',
    # Espaco
    'moon_dusted_02', 'metal_plate_02',
    # Savana / Quenia / Australia
    'withered_grass', 'red_laterite_soil_stones', 'red_sand', 'cracked_red_ground',
    # India / China / Tailandia
    'red_sandstone_wall', 'red_sandstone_pavement', 'grey_roof_tiles', 'stone_block_wall',
    'grey_stone_path', 'monastery_stone_floor', 'white_plaster_02', 'red_slate_roof_tiles_01',
    # Grecia / Italia
    'marble_01', 'white_sandstone_blocks_02', 'roof_tiles', 'yellow_plaster', 'patterned_cobblestone',
    # Marrocos
    'patterned_clay_plaster', 'sand_02', 'marble_mosaic_tiles',
    # Madeira nordica / russa / canadense
    'weathered_brown_planks', 'wood_trunk_wall', 'roof_slates_02',
]

MODELS = [
    'pine_tree_01', 'fir_sapling_medium', 'quiver_tree_01', 'quiver_tree_02',
    'namaqualand_cliff_01', 'namaqualand_boulder_02', 'moon_rock_01', 'moon_rock_03', 'moon_rock_05',
    'rock_face_01', 'lambis_shell', 'grass_medium_01', 'shrub_02', 'wild_rooibos_bush',
    'dead_quiver_trunk', 'rock_moss_set_01', 'coast_rocks_01',
]


def main():
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(download_texture, TEXTURES))
        list(ex.map(download_model, MODELS))
    print('[L2-5-CC0] Curated Poly Haven CC0-1.0 assets ready!')


if __name__ == '__main__':
    main()
