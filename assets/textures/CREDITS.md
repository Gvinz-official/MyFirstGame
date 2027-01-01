# Texture credits

All textures in this folder are from **Poly Haven** (https://polyhaven.com), licensed **CC0**
(public domain: free for commercial use, no attribution required). Downloaded 2026-12-11 at 1K or 2K,
JPG (re-saved at quality 82–90; 2K roughness maps downscaled to 1K): color (`_diff`), OpenGL normal map (`_nor_gl`), roughness (`_rough`).

| Folder | Poly Haven asset | Real size | Used for |
|---|---|---|---|
| wood_floor_worn | Wood Floor Worn | 2 m | wooden floors |
| beige_wall_001 | Beige Wall 001 | 3 m | walls (tinted per room and reality) |
| white_plaster_02 | White Plaster 02 | 1 m | ceilings, stair landing (darkened) |
| floor_tiles_06 | Floor Tiles 06 | 3 m (used at 1.5 m) | kitchen and bathroom floors |
| dark_wood | Dark Wood | 2 m | dark furniture, doors frames |
| wood_table_001 | Wood Table 001 | 1.5 m | light furniture |
| herringbone_parquet | Herringbone Parquet | 3.4 m | apartment wooden floors (2K) |
| beige_wall_002 | Beige Wall 002 | 3 m | apartment walls (2K) |
| white_stucco | White Stucco | 2 m | ceilings (2K) |
| interior_tiles | Interior Tiles | 1.9 m | kitchen and bathroom floors (2K) |
| worn_tile_floor | Worn Tile Floor | 2 m | reserve (2K) |
| terrazzo_tiles | Terrazzo Tiles | 2 m | school corridors and lobby (2K) |
| laminate_floor_02 | Laminate Floor 02 | 1.7 m | school classrooms (2K) |
| plastered_wall | Plastered Wall | 2 m | school walls (2K) |
| concrete_floor_worn_001 | Concrete Floor Worn 001 | 3 m | stair landing, debris |
| worn_plaster_wall | Worn Plaster Wall | 1.8 m | stair landing walls |
| american_walnut_veneer | American Walnut Veneer | 1 m | dark furniture, doors |
| oak_veneer_01 | Oak Veneer 01 | 1.83 m | light furniture |
| velour_velvet | Velour Velvet | 0.28 m | sofa, chair cushions |
| rough_linen | Rough Linen | 0.27 m | bedding |
| cotton_jersey | Cotton Jersey | 0.26 m | Lina's blanket |
| caban | Caban | 0.27 m | coat, blue blanket |
| wool_boucle | Wool Boucle | 0.35 m | rugs, teddy bear |
| poly_wool_herringbone | Poly Wool Herringbone | 0.27 m | upholstery |
| brown_leather | Brown Leather | 0.4 m | leather details |
| painted_metal_shutter | Painted Metal Shutter | 2 m | school lockers and metal furniture |
| cobblestone_pavement | Cobblestone Pavement | 2.5 m | square cobbles |
| patterned_paving | Patterned Paving | 2 m | sidewalks, plaza paving |
| plaster_brick_01 | Plaster Brick 01 | 2.7 m | facades |
| painted_plaster_wall | Painted Plaster Wall | 2 m | facades, town hall |
| asphalt_02 | Asphalt 02 | 3 m | street |
| dark_brick_wall | Dark Brick Wall | 1.05 m | facades |
| granite_tile | Granite Tile | 2.3 m | fountain, steps, plinths |
| rusty_metal_02 | Rusty Metal 02 | 1 m | tram details, kiosk |
| green_metal_rust | Green Metal Rust | 1 m | kiosk, tram |
| grey_roof_tiles | Grey Roof Tiles | 3 m | roofs, tower spire |

Import settings: VRAM compressed, mipmaps on, normal maps flagged as normal maps.
Materials use world triplanar mapping (`tools/build_apartment.py`), so box geometry needs no UVs.

## Pictures (`pictures/`)

| File | Source | License |
|---|---|---|
| `family_photo_restored.jpg`, `family_photo_torn.jpg` | Generated with ElevenLabs Image (model gpt-image-2.5-sunburst), source `tools/source_images/family_photo.png`; aged and torn by `tools/prepare_photos.py` | Regenerated 2026-12-13 on the paid ElevenLabs Starter plan (commercial license). Re-check current ElevenLabs terms before release. |
| `class_photo_full.jpg`, `class_photo_missing.jpg` | Generated with ElevenLabs Image (model gpt-image-2.5-sunburst), source `tools/source_images/class_photo.png`; sign rewritten in Russian, Lina removed on the "missing" version by `tools/prepare_photos.py` | Same as above |
| `drawing_*.png` | Drawn procedurally by `tools/generate_drawings.py` (Pillow). Captions use DejaVu Sans Bold (Bitstream Vera / DejaVu license, permissive) | Project's own asset |
| `sq_*.png` (signs, posters, timetable, clock face, lit windows) | Drawn procedurally by `tools/generate_square_textures.py` (Pillow, DejaVu fonts) | Project's own asset |
| `ar_*.png` (Memory Archive signs, logo, birthday card, Anna's notes, patient board, screens) | Drawn procedurally by `tools/generate_archive_textures.py` (Pillow, DejaVu fonts) | Project's own asset |

The people in the generated photos are fictional.

## UI art (`assets/ui/`)

| File | Source | License |
|---|---|---|
| `end_thanks.webp` | Final "Спасибо за игру!" artwork, provided by the project author | Project's own asset (check the terms of the tool it was made with before a commercial release) |
| `../ui/icon.png`, `../ui/icon.ico` | Game icon (teddy bear by the broken window), cropped from artwork provided by the project author (`tools/source_images/icon_source.webp`) | Project's own asset (check the terms of the tool it was made with before a commercial release) |
| `journal_paper.png` | Drawn procedurally by `tools/generate_ui_journal.py` (Pillow) | Project's own asset |

## Added with tools/fetch_polyhaven_textures.py

| Folder | Poly Haven asset | Real size | Authors | Page |
|---|---|---|---|---|
| bark_brown_02 | Bark Brown 02 | 1 m | Rob Tuytel | https://polyhaven.com/a/bark_brown_02 |

