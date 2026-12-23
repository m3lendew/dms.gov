"""Which scanned surface stands in for which material of the scenes.

The key is the start of a material's name in kit.mat(); the longest key that fits is used.
The value is (scan, width in metres that one picture covers, strength 0 to 1), and after that, if wanted,
(second scan, its width, share of the surface 0 to 1): the second one shows in patches, for damage.
The scan gives the detail, wear and roughness; the scene keeps its own colour.
Use plain scans only: one with its own tiles or planks would cross the grid the scene already draws.
Look at the scan itself before choosing it: painted_concrete, for one, is peeling green paint.
"""

PEEL = ('worn_plaster_wall', 3.1)

MATERIALS = {
    # walls and ceilings
    'corridorwall': ('grey_plaster', 3.4, 0.45), 'dado': ('beige_wall_001', 2.0, 1.0, 'painted_concrete', 2.6, 0.10), 'wardwall': ('white_plaster_02', 2.6, 0.9, *PEEL, 0.14),
    'canteenwall': ('grey_plaster', 3.4, 0.5), 'officewall': ('grey_plaster', 3.0, 0.45), 'copywall': ('grey_plaster', 3.0, 0.45), 'clockwall': ('worn_plaster_wall', 2.2, 1.0),
    'r14wall': ('grey_plaster_02', 2.6, 0.9, *PEEL, 0.12), 'mallwall': ('beige_wall_002', 2.0, 0.8), 'hallup': ('grey_plaster', 3.6, 0.55), 'playwall': ('beige_wall_002', 2.2, 0.8),
    'pinkwall': ('plastered_wall', 2.0, 0.8), 'plaster': ('white_plaster_02', 3.0, 0.9, *PEEL, 0.10), 'hallplaster': ('grey_plaster_02', 2.8, 0.8, *PEEL, 0.05),
    'floodwall': ('concrete_wall_003', 2.8, 0.9, *PEEL, 0.18), 'vaultwall': ('concrete_wall_008', 2.5, 1.0), 'stairwall': ('grey_plaster', 2.8, 0.7, 'peeling_painted_wall', 1.8, 0.10),
    'hotelpaper': ('grey_plaster', 2.4, 0.35), 'hotelceiling': ('white_stucco', 1.4, 1.0), 'hallbrick': ('beige_wall_002', 1.8, 0.8), 'lobbywall': ('grey_plaster', 3.2, 0.4),
    'wallpaper': ('grey_plaster', 2.6, 0.45), 'hotelceil': ('white_plaster_02', 3.0, 0.5), 'bigsheet': ('white_plaster_02', 2.0, 0.3), 'hallacoustic': ('grey_plaster', 3.2, 0.4),
    'acoustic': ('grey_plaster', 3.7, 0.5),
    # concrete, outside walls, roads
    'conc': ('concrete_wall_006', 2.5, 0.8), 'annexconc': ('concrete_wall_007', 3.4, 0.9), 'stairconc': ('concrete_wall_008', 2.2, 1.0), 'shaftwall': ('concrete_wall_006', 2.4, 1.0),
    'render': ('white_plaster_02', 3.0, 0.8, 'concrete_wall_003', 3.4, 0.20), 'drive': ('concrete_wall_006', 3.0, 0.7), 'asphalt': ('worn_asphalt', 2.0, 1.0), 'path': ('worn_asphalt', 2.0, 1.0),
    'vaultfloor': ('concrete_floor_02', 2.4, 0.9), 'shingle': ('asphalt_02', 1.5, 0.8), 'siding': ('grey_plaster', 2.4, 0.6), 'boards': ('grey_plaster', 2.4, 0.5), 'hall': ('grey_plaster_02', 2.4, 0.6),
    # floors
    'lino': ('concrete_floor_02', 3.0, 0.30), 'terrazzo': ('concrete_floor_02', 3.2, 0.25), 'mallfloor': ('concrete_floor_02', 3.4, 0.20), 'parquet': ('wood_table_worn', 1.4, 0.45),
    'carpet': ('curly_teddy_natural', 0.34, 1.0), 'hotelcarpet': ('curly_teddy_natural', 0.30, 0.8), 'partycarpet': ('curly_teddy_natural', 0.34, 1.0), 'playfloor': ('curly_teddy_natural', 0.30, 1.0),
    'shag': ('curly_teddy_natural', 0.6, 0.9), 'hallfloor': ('wood_table_worn', 1.6, 0.4),
    # tile, wood, metal, cloth
    'pool': ('white_plaster_02', 3.0, 0.35), 'basetile': ('grey_plaster_02', 2.6, 0.7), 'basefloor': ('grey_plaster_02', 2.6, 0.7), 'wardtile': ('grey_plaster', 2.6, 0.5), 'obs': ('grey_plaster', 3.0, 0.4),
    'panelling': ('walnut_veneer', 1.2, 0.9), 'hoteldoor': ('walnut_veneer', 1.2, 0.9), 'hoteltrim': ('walnut_veneer', 1.2, 0.8), 'lobbywood': ('walnut_veneer', 1.2, 0.8),
    'oakchair': ('oak_veneer_01', 0.8, 0.9), 'desktop': ('wood_table_worn', 1.4, 0.5), 'stagefront': ('walnut_veneer', 1.2, 0.8), 'ply': ('plywood', 1.0, 0.7), 'beech': ('plywood', 1.0, 0.6),
    'cabinet': ('green_metal_rust', 1.3, 0.6), 'locker': ('green_metal_rust', 1.3, 0.6), 'copierbody': ('grey_plaster', 1.6, 0.25), 'shutter': ('green_metal_rust', 1.6, 0.6),
    'vinyl': ('brown_leather', 0.7, 0.35), 'velvet': ('velour_velvet', 0.5, 0.9), 'curtain': ('hessian_230', 0.5, 0.7), 'sofa': ('velour_velvet', 0.5, 0.9), 'sheet': ('rough_linen', 0.5, 0.8), 'spread': ('waffle_pique_cotton', 0.4, 0.8),
    'wool': ('polar_fleece', 0.35, 1.0), 'coat': ('polar_fleece', 0.25, 0.8), 'shoeleather': ('brown_leather', 0.25, 0.8), 'leather': ('brown_leather', 0.3, 0.9), 'door(': ('grey_plaster', 2.0, 0.3),
    # ground
    'lawn': ('leafy_grass', 2.0, 1.0), 'turf': ('leafy_grass', 2.0, 1.0), 'field': ('brown_mud_03', 2.4, 1.0), 'spoil': ('brown_mud_03', 1.4, 1.0), 'road': ('brown_mud_03', 2.4, 0.9),
}

# How deep the surface really is, in metres from its highest to its lowest point. These are cut into the wall or ground
# as true geometry when it is laid with kit.surface(), so that light catches it; anything else gets shading only, at DEPTH.
DEPTH = 0.014
RELIEF = {
    'corridorwall': 0.007, 'wardwall': 0.012, 'canteenwall': 0.007, 'officewall': 0.006, 'copywall': 0.006, 'clockwall': 0.012, 'r14wall': 0.010, 'hallup': 0.008, 'hallplaster': 0.012,
    'plaster': 0.012, 'floodwall': 0.018, 'vaultwall': 0.014, 'stairwall': 0.010, 'pinkwall': 0.008, 'playwall': 0.006, 'mallwall': 0.006, 'annexconc': 0.016, 'stairconc': 0.014, 'shaftwall': 0.020,
    'field': 0.060, 'spoil': 0.060, 'road': 0.050, 'mud': 0.050, 'lawn': 0.045, 'turf': 0.045, 'asphalt': 0.014, 'path': 0.014, 'drive': 0.010,
    # joinery, floors, cloth and paint: shading only, and slight
    'panelling': 0.0015, 'hoteldoor': 0.001, 'hoteltrim': 0.001, 'lobbywood': 0.0015, 'oakchair': 0.001, 'desktop': 0.001, 'stagefront': 0.0015, 'ply': 0.0008, 'beech': 0.0008, 'parquet': 0.0012, 'hallfloor': 0.002,
    'lino': 0.002, 'terrazzo': 0.0010, 'mallfloor': 0.0008, 'cabinet': 0.002, 'locker': 0.002, 'copierbody': 0.0012, 'shutter': 0.002, 'door(': 0.001, 'vinyl': 0.003,
    'velvet': 0.002, 'curtain': 0.002, 'sofa': 0.002, 'sheet': 0.0015, 'spread': 0.004, 'wool': 0.003, 'coat': 0.003, 'shoeleather': 0.0012, 'leather': 0.0015,
    'hotelpaper': 0.002, 'wallpaper': 0.002, 'lobbywall': 0.004, 'hotelceil': 0.003, 'bigsheet': 0.003, 'acoustic': 0.003, 'hallacoustic': 0.004, 'pool': 0.0012, 'basetile': 0.002, 'basefloor': 0.002, 'wardtile': 0.002, 'obs': 0.004,
    'carpet': 0.010, 'hotelcarpet': 0.008, 'partycarpet': 0.010, 'playfloor': 0.010, 'shag': 0.020,
}

# These keep the colours of the scan as well; for all others only its light and dark is used
COLOURED = {'leafy_grass', 'withered_grass', 'concrete_wall_003', 'worn_plaster_wall', 'brown_mud_03', 'walnut_veneer', 'oak_veneer_01', 'wood_table_worn'}

# Scanned objects, with the size of their pictures. Small or distant things need no more than 1k.
PROPS = {
    'plastic_monobloc_chair_01': '2k', 'street_lamp_01': '2k', 'grass_medium_01': '2k', 'grass_medium_02': '2k', 'grass_bermuda_01': '1k',
    'old_bed_frame': '2k', 'television_02': '2k', 'gamepad': '2k', 'gaming_console': '1k', 'metal_office_desk': '2k', 'SchoolChair_01': '1k',
    'vintage_oil_lamp': '2k', 'painted_wooden_chair_02': '1k', 'rusted_spade_01': '1k', 'dry_branches_medium_01': '1k',
    'korean_fire_extinguisher_01': '1k', 'fire_alarm': '1k', 'cardboard_box_01': '2k', 'clipboard': '1k', 'stationery_supplies': '1k', 'binder_notebook': '1k',
    'plastic_bottle_gallon': '1k', 'metal_trash_can': '1k', 'utility_box_02': '1k', 'exterior_aircon_unit': '1k', 'wheelchair_01': '1k', 'tool_cart': '1k',
    'potted_plant_02': '1k', 'Sofa_01': '2k', 'WetFloorSign_01': '1k', 'power_box_01': '1k', 'shrub_01': '1k', 'security_camera_01': '1k',
}

# Skies
SKIES = {'kloofendal_48d_partly_cloudy_puresky': '4k', 'autumn_field_puresky': '4k'}


# Polish and water. Name prefix: (film, how sharp it mirrors, share of the surface under standing water).
# This is what lets a floor give back the lamps above it; walls, cloth and dry ground have none.
GLOSS = {
    'lino': (0.75, 0.085, 0.0), 'terrazzo': (0.95, 0.055, 0.0), 'mallfloor': (0.95, 0.045, 0.0), 'floorband': (0.95, 0.045, 0.0), 'parquet': (0.90, 0.075, 0.0),
    'insidefloor': (0.35, 0.18, 0.0), 'basefloor': (0.45, 0.10, 0.34), 'basetile': (0.55, 0.09, 0.0), 'wardtile': (0.55, 0.09, 0.0), 'vaultfloor': (0.10, 0.20, 0.30),
    'asphalt': (0.15, 0.20, 0.42), 'path': (0.10, 0.22, 0.30), 'drive': (0.05, 0.25, 0.24), 'annexconc': (0.0, 0.3, 0.0),
}
