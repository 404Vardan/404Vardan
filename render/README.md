# How the artwork is made

Path-traced in Blender (Cycles) from Python. To change it:

1. With Python 3.11: `pip install bpy==4.5.18 numpy scipy scikit-image pillow`
2. Put `BagelFatOne.ttf`, `DelaGothicOne.ttf` and `FamiljenBold.ttf` (Familjen Grotesk at weight 700, overlaps removed) in `fonts/`. All are on Google Fonts under the OFL.
3. From the repo root (use `720 576` for the project posters) run `python render/fields.py`, then for example `python render/hero.py out 1100 250 14 "range(144)"`. The arguments are output folder, width, height, samples and frames.
4. Join the frames with ffmpeg: `hero` at 18 fps, `sentinel` and `saarthi` at 18 fps.

The four small posters come from `render/minis.py`, for example `python render/minis.py break out 720 576 12 "range(72)"`. The names are `break`, `twin`, `arch` and `valley`.
