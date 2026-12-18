"""
    Purpose:
        Standalone projection tuner: load a single image onto a fixed Cartopy
        coastline map (driven by the campaign profile) and tune only the image
        overlay's projection and extent via sliders / text entry until the image
        aligns with the coastlines. Saves tuned corners to image_corners.json.
    Inputs:
        image_file: path to image (PNG/JPG/TIFF), chosen via file dialog at startup
        profile:    campaign profile dict from profiles.txt (sets the basemap;
                    coastlines never change when sliders move)
    Outputs:
        image_corners.json updated with tuned corner coordinates and projection params
    Dependencies:
        tkinter, matplotlib, cartopy, PIL/Pillow, numpy, json
    Required files:
        movinglines/profiles.txt
        movinglines/image_corners.json (optional, created/updated on save)
    Example:
        python movinglines/proj_tune.py
        python -m movinglines.proj_tune
    Modification History:
        Written: Samuel LeBlanc, 2026-12-17, Santa Cruz, CA
        Modified: Samuel LeBlanc, 2026-12-17, Santa Cruz, CA
                - Basemap fixed to profile; sliders/dropdown control image CRS only
                - Added projection-type Combobox for the image layer
                - Added Entry widgets alongside each slider for manual input
                - Redraw only removes/re-adds the imshow artist (no map rebuild)
        Modified: Samuel LeBlanc, 2026-12-17, Santa Cruz, CA
                - Expanded PROJ_LIST to 21 projections (Gnomonic, AzimuthalEquidistant,
                  TransverseMercator, NearsidePerspective, Geostationary, etc.)
                - Added PROJ_PARAMS table defining projection-specific extra sliders
                - Dynamic extra-param panel shows/hides relevant sliders per projection
                - make_projection now receives extra_kwargs for the tuner-specific params
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os, json
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import cartopy.crs as ccrs

try:
    import map_interactive as mi
    import ml as ml_mod
    from map_interactive import pll
except ModuleNotFoundError:
    from . import map_interactive as mi
    from . import ml as ml_mod
    from .map_interactive import pll

# Projections available in the image-projection dropdown
PROJ_LIST = [
    # Geographic / simple cylindrical
    'PlateCarree', 'Mercator', 'Miller', 'Sinusoidal', 'Robinson',
    'EqualEarth', 'Mollweide', 'InterruptedGoodeHomolosine',
    # Azimuthal
    'Gnomonic', 'Orthographic', 'AzimuthalEquidistant',
    'LambertAzimuthalEqualArea', 'Stereographic',
    'NorthPolarStereo', 'SouthPolarStereo',
    # Conic
    'LambertConformal', 'AlbersEqualArea', 'EquidistantConic',
    # Transverse / special
    'TransverseMercator',
    # Perspective / satellite
    'NearsidePerspective', 'Geostationary',
]

# Extra projection-specific sliders: proj_name -> list of
#   (tk_var_key, label, from_, to_, default, resolution)
# 'standard_parallels' uses a special two-value widget; flag it with sp=True
_SP_MAX   = 35e6   # [m] max extent for perspective projections
_SAT_H    = 35785831.0  # [m] GEO orbit altitude

PROJ_PARAMS = {
    # --- projections with false easting/northing only ---
    'AzimuthalEquidistant': [
        ('false_easting',  'FE [m]', -5e6, 5e6, 0.0, 1e4),
        ('false_northing', 'FN [m]', -5e6, 5e6, 0.0, 1e4),
    ],
    'Sinusoidal': [
        ('false_easting',  'FE [m]', -5e6, 5e6, 0.0, 1e4),
        ('false_northing', 'FN [m]', -5e6, 5e6, 0.0, 1e4),
    ],
    'EqualEarth': [
        ('false_easting',  'FE [m]', -5e6, 5e6, 0.0, 1e4),
        ('false_northing', 'FN [m]', -5e6, 5e6, 0.0, 1e4),
    ],
    'Mollweide': [
        ('false_easting',  'FE [m]', -5e6, 5e6, 0.0, 1e4),
        ('false_northing', 'FN [m]', -5e6, 5e6, 0.0, 1e4),
    ],
    'Robinson': [
        ('false_easting',  'FE [m]', -5e6, 5e6, 0.0, 1e4),
        ('false_northing', 'FN [m]', -5e6, 5e6, 0.0, 1e4),
    ],
    'LambertAzimuthalEqualArea': [
        ('false_easting',  'FE [m]', -5e6, 5e6, 0.0, 1e4),
        ('false_northing', 'FN [m]', -5e6, 5e6, 0.0, 1e4),
    ],
    # --- Stereographic: false_easting, false_northing, true_scale_latitude, scale_factor ---
    'Stereographic': [
        ('false_easting',       'FE [m]',    -5e6,  5e6,  0.0,    1e4),
        ('false_northing',      'FN [m]',    -5e6,  5e6,  0.0,    1e4),
        ('true_scale_latitude', 'TSL [°]',   -90,   90,   0.0,    0.5),
        ('scale_factor',        'Scale',     0.5,   1.5,  1.0,    0.001),
    ],
    # --- Polar stereo: only true_scale_latitude varies; central_latitude fixed ---
    'NorthPolarStereo': [
        ('true_scale_latitude', 'TSL [°]',   0,   90,  70.0,  0.5),
    ],
    'SouthPolarStereo': [
        ('true_scale_latitude', 'TSL [°]', -90,    0, -70.0,  0.5),
    ],
    # --- Mercator ---
    'Mercator': [
        ('false_easting',       'FE [m]',    -5e6,  5e6,  0.0,  1e4),
        ('false_northing',      'FN [m]',    -5e6,  5e6,  0.0,  1e4),
        ('scale_factor',        'Scale',     0.5,   1.5,  1.0,  0.001),
        ('latitude_true_scale', 'LatTS [°]', -90,   90,   0.0,  0.5),
    ],
    # --- Transverse Mercator ---
    'TransverseMercator': [
        ('false_easting',  'FE [m]',  -5e6,  5e6, 0.0,   1e4),
        ('false_northing', 'FN [m]',  -5e6,  5e6, 0.0,   1e4),
        ('scale_factor',   'Scale',   0.5,   1.5, 1.0,   0.001),
    ],
    # --- Conic projections: standard_parallels pair ---
    'LambertConformal': [
        ('false_easting',    'FE [m]',  -5e6, 5e6,  0.0,  1e4),
        ('false_northing',   'FN [m]',  -5e6, 5e6,  0.0,  1e4),
        ('std_par_1',        'SP1 [°]', -90,   90, 30.0,  0.5),
        ('std_par_2',        'SP2 [°]', -90,   90, 60.0,  0.5),
    ],
    'AlbersEqualArea': [
        ('false_easting',    'FE [m]',  -5e6, 5e6,  0.0,  1e4),
        ('false_northing',   'FN [m]',  -5e6, 5e6,  0.0,  1e4),
        ('std_par_1',        'SP1 [°]', -90,   90, 20.0,  0.5),
        ('std_par_2',        'SP2 [°]', -90,   90, 50.0,  0.5),
    ],
    'EquidistantConic': [
        ('false_easting',    'FE [m]',  -5e6, 5e6,  0.0,  1e4),
        ('false_northing',   'FN [m]',  -5e6, 5e6,  0.0,  1e4),
        ('std_par_1',        'SP1 [°]', -90,   90, 20.0,  0.5),
        ('std_par_2',        'SP2 [°]', -90,   90, 50.0,  0.5),
    ],
    # --- Nearside perspective ---
    'NearsidePerspective': [
        ('satellite_height', 'Alt [m]', 2e5,  _SP_MAX, _SAT_H, 1e5),
        ('false_easting',    'FE [m]',  -5e6, 5e6,     0.0,    1e4),
        ('false_northing',   'FN [m]',  -5e6, 5e6,     0.0,    1e4),
    ],
    # --- Geostationary ---
    'Geostationary': [
        ('satellite_height', 'Alt [m]', 2e5,  _SP_MAX, _SAT_H, 1e5),
        ('false_easting',    'FE [m]',  -5e6, 5e6,     0.0,    1e4),
        ('false_northing',   'FN [m]',  -5e6, 5e6,     0.0,    1e4),
    ],
}

# Keys that must be combined as a tuple before passing to Cartopy
_STANDARD_PARALLELS_KEYS = frozenset({'std_par_1', 'std_par_2'})

# Only PlateCarree extents are naturally in degrees; all others use metres
_GEO_PROJS  = frozenset({'PlateCarree'})
_METER_MAX  = 1.5e7   # symmetric extent slider range for projected CRS [m]
_METER_RES  = 50000   # slider resolution for projected extents [m]


class ProjTuner:
    """
    Purpose:
        Interactive Tkinter+Matplotlib window for tuning an image overlay's
        projection and extent against a fixed Cartopy coastline basemap.
        The basemap is built once from the selected campaign profile and never
        changes; only the image layer is updated when sliders or entries change.
    Inputs:
        image_path [str]: path to image file
        profile    [dict]: campaign profile dict from profiles.txt
    Outputs:
        Side-effects: draws GUI window; writes image_corners.json on save
    Dependencies:
        tkinter, matplotlib, cartopy, PIL, numpy
    Modification History:
        Written: Samuel LeBlanc, 2026-12-17, Santa Cruz, CA
    """

    def __init__(self, image_path, profile):
        self.image_path = image_path
        self.profile    = profile
        self.img_artist = None   # reference to the current imshow artist
        self.sliders    = {}     # key → tk.Scale; used by _update_extent_ranges

        self.root = tk.Tk()
        self.root.title('Projection Tuner — {}'.format(os.path.basename(image_path)))
        self.root.geometry('1400x840')

        self.fig = Figure(figsize=(9, 7))
        self._load_image()
        self._build_layout()
        self._init_vars()
        self._build_controls(self.right_frame)
        self._build_basemap()   # builds coastline map once; never rebuilt on slider change
        self._update_image()    # adds initial image overlay

    # ------------------------------------------------------------------
    # Setup helpers
    # ------------------------------------------------------------------

    def _load_image(self):
        'Load image; normalise to RGB or RGBA numpy array.'
        from PIL import Image
        self.img = Image.open(self.image_path)
        if self.img.mode not in ('RGB', 'RGBA'):
            self.img = self.img.convert('RGBA')
        self.img_array = np.array(self.img)

    def _build_layout(self):
        'Split window: map canvas left, control panel right.'
        self.left_frame = ttk.Frame(self.root)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.right_frame = ttk.Frame(self.root, width=360)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
        self.right_frame.pack_propagate(False)
        self.canvas = FigureCanvasTkAgg(self.fig, self.left_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _init_vars(self):
        'Initialise Tkinter variables from profile defaults.'
        p = self.profile
        # Image CRS
        self.var_proj = tk.StringVar(value=p.get('proj', 'PlateCarree'))
        self.var_lon0 = tk.DoubleVar(value=float(pll(p.get('lon_0', 0))))
        self.var_lat0 = tk.DoubleVar(value=float(pll(p.get('lat_0', 0))))
        # Image extent in image-CRS units (degrees or metres depending on projection)
        self.var_ll_x = tk.DoubleVar(value=float(pll(p['Lon_range'][0])))
        self.var_ur_x = tk.DoubleVar(value=float(pll(p['Lon_range'][1])))
        self.var_ll_y = tk.DoubleVar(value=float(pll(p['Lat_range'][0])))
        self.var_ur_y = tk.DoubleVar(value=float(pll(p['Lat_range'][1])))
        # Display options
        self.var_img_on_top = tk.BooleanVar(value=False)
        self.var_alpha      = tk.DoubleVar(value=0.6)
        # Extra projection-specific params: key -> DoubleVar
        self.extra_vars = {}
        for params in PROJ_PARAMS.values():
            for key, _label, _lo, _hi, default, _res in params:
                if key not in self.extra_vars:
                    self.extra_vars[key] = tk.DoubleVar(value=default)

    # ------------------------------------------------------------------
    # Control panel
    # ------------------------------------------------------------------

    def _build_controls(self, parent):
        'Populate the right panel.'
        pad = {'padx': 6, 'pady': 3}

        # --- Image projection group ---
        proj_grp = ttk.LabelFrame(parent, text='Image projection')
        proj_grp.pack(fill=tk.X, **pad)

        prow = ttk.Frame(proj_grp)
        prow.pack(fill=tk.X, padx=4, pady=3)
        ttk.Label(prow, text='Type', width=9, anchor='w').pack(side=tk.LEFT)
        cb = ttk.Combobox(prow, textvariable=self.var_proj, values=PROJ_LIST,
                          state='readonly', width=24)
        cb.pack(side=tk.LEFT, padx=(2, 0))
        cb.bind('<<ComboboxSelected>>', self._on_proj_change)

        self._make_slider(proj_grp, 'lon_0', self.var_lon0, -180, 180, 0.5)
        self._make_slider(proj_grp, 'lat_0', self.var_lat0,  -90,  90, 0.5)

        # --- Extra projection params group (shown/hidden per projection) ---
        self.extra_grp = ttk.LabelFrame(parent, text='Projection parameters')
        self.extra_grp.pack(fill=tk.X, **pad)
        # Pre-build one Frame per (key, proj) row; store by key for show/hide
        self._extra_rows = {}   # key -> Frame widget
        seen_keys = set()
        for proj, params in PROJ_PARAMS.items():
            for key, label, lo, hi, default, res in params:
                if key not in seen_keys:
                    frm = self._make_slider(self.extra_grp, label,
                                            self.extra_vars[key], lo, hi, res)
                    self._extra_rows[key] = frm
                    frm.pack_forget()   # hidden until the right projection is selected
                    seen_keys.add(key)
        self._show_extra_params(self.var_proj.get())

        # --- Image extent group ---
        ext_grp = ttk.LabelFrame(parent, text='Image extent  (image-CRS units)')
        ext_grp.pack(fill=tk.X, **pad)
        self._make_slider(ext_grp, 'X min', self.var_ll_x, -180, 180, 0.5, key='ll_x')
        self._make_slider(ext_grp, 'X max', self.var_ur_x, -180, 180, 0.5, key='ur_x')
        self._make_slider(ext_grp, 'Y min', self.var_ll_y,  -90,  90, 0.5, key='ll_y')
        self._make_slider(ext_grp, 'Y max', self.var_ur_y,  -90,  90, 0.5, key='ur_y')
        self._update_extent_ranges()   # set correct range for the initial projection

        # --- Display group ---
        disp_grp = ttk.LabelFrame(parent, text='Display')
        disp_grp.pack(fill=tk.X, **pad)
        ttk.Checkbutton(disp_grp, text='Image on top of coastlines',
                        variable=self.var_img_on_top,
                        command=self._update_image).pack(anchor='w', padx=4, pady=2)
        self._make_slider(disp_grp, 'Alpha', self.var_alpha, 0.0, 1.0, 0.05)

        # --- Coordinate readout ---
        self.coord_lbl = ttk.Label(parent, text='Image corners: --', wraplength=340,
                                   foreground='grey', font=('Courier', 9))
        self.coord_lbl.pack(fill=tk.X, padx=6, pady=4)

        ttk.Label(parent, text='Note: first run may download NaturalEarth data.',
                  foreground='grey', wraplength=340,
                  font=('TkSmallCaptionFont',)).pack(fill=tk.X, padx=6, pady=(0, 2))

        ttk.Button(parent, text='Save to image_corners.json',
                   command=self._save_corners).pack(fill=tk.X, padx=6, pady=6)

    def _make_slider(self, parent, label, var, from_, to, resolution=0.5, key=None):
        'One row: Label | Scale | Entry.  Slider release and Entry commit both call _update_image.'
        frm = ttk.Frame(parent)
        frm.pack(fill=tk.X, padx=4, pady=2)
        ttk.Label(frm, text=label, width=9, anchor='w').pack(side=tk.LEFT)
        entry = ttk.Entry(frm, textvariable=var, width=11)
        entry.pack(side=tk.RIGHT)
        entry.bind('<Return>',   lambda e: self._update_image())
        entry.bind('<FocusOut>', lambda e: self._update_image())
        s = tk.Scale(frm, variable=var, from_=from_, to=to, orient=tk.HORIZONTAL,
                     resolution=resolution, showvalue=0, length=130)
        s.pack(side=tk.LEFT, fill=tk.X, expand=True)
        s.bind('<ButtonRelease-1>', lambda e: self._update_image())
        if key:
            self.sliders[key] = s
        return frm

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_proj_change(self, event=None):
        proj = self.var_proj.get()
        self._show_extra_params(proj)
        self._update_extent_ranges()
        self._update_image()

    def _show_extra_params(self, proj):
        'Pack only the extra-param rows relevant to the selected projection.'
        active_keys = {spec[0] for spec in PROJ_PARAMS.get(proj, [])}
        for key, frm in self._extra_rows.items():
            if key in active_keys:
                frm.pack(fill=tk.X, padx=4, pady=2)
            else:
                frm.pack_forget()

    def _update_extent_ranges(self):
        'Switch extent slider range between degrees and metres based on projection.'
        if self.var_proj.get() in _GEO_PROJS:
            self.sliders['ll_x'].config(from_=-180, to=180,      resolution=0.5)
            self.sliders['ur_x'].config(from_=-180, to=180,      resolution=0.5)
            self.sliders['ll_y'].config(from_= -90, to= 90,      resolution=0.5)
            self.sliders['ur_y'].config(from_= -90, to= 90,      resolution=0.5)
        else:
            self.sliders['ll_x'].config(from_=-_METER_MAX, to=_METER_MAX, resolution=_METER_RES)
            self.sliders['ur_x'].config(from_=-_METER_MAX, to=_METER_MAX, resolution=_METER_RES)
            self.sliders['ll_y'].config(from_=-_METER_MAX, to=_METER_MAX, resolution=_METER_RES)
            self.sliders['ur_y'].config(from_=-_METER_MAX, to=_METER_MAX, resolution=_METER_RES)

    # ------------------------------------------------------------------
    # Map and image rendering
    # ------------------------------------------------------------------

    def _build_basemap(self):
        'Build the coastline basemap once from the campaign profile; never called again.'
        self.fig.clf()
        self.m = mi.build_basemap(fig=self.fig, profile=self.profile, larger=False)
        self.img_artist = None

    def _make_image_crs(self):
        'Build a Cartopy CRS for the image from the dropdown, centre sliders, and extra params.'
        proj = self.var_proj.get()
        fake = {'proj': proj, 'lon_0': self.var_lon0.get(), 'lat_0': self.var_lat0.get()}
        # Collect active extra params for this projection
        extra = {}
        for key, _lbl, _lo, _hi, _def, _res in PROJ_PARAMS.get(proj, []):
            val = self.extra_vars[key].get()
            if key in _STANDARD_PARALLELS_KEYS:
                continue   # handled separately below
            extra[key] = val
        # Combine std_par_1 / std_par_2 into the standard_parallels tuple if present
        active_keys = {s[0] for s in PROJ_PARAMS.get(proj, [])}
        if 'std_par_1' in active_keys and 'std_par_2' in active_keys:
            extra['standard_parallels'] = (self.extra_vars['std_par_1'].get(),
                                           self.extra_vars['std_par_2'].get())
        try:
            return mi.make_projection(fake, extra_kwargs=extra if extra else None)
        except Exception as e:
            print('Image CRS error (falling back to PlateCarree): {}'.format(e))
            return ccrs.PlateCarree()

    def _update_image(self):
        'Remove the previous image artist and redraw with current control values.'
        try:
            if self.img_artist is not None:
                self.img_artist.remove()
                self.img_artist = None
            img_crs        = self._make_image_crs()
            ll_x, ur_x     = self.var_ll_x.get(), self.var_ur_x.get()
            ll_y, ur_y     = self.var_ll_y.get(), self.var_ur_y.get()
            zorder         = 3 if self.var_img_on_top.get() else 0
            self.img_artist = self.m.imshow(
                self.img_array, origin='upper',
                transform=img_crs,
                extent=[ll_x, ur_x, ll_y, ur_y],
                alpha=self.var_alpha.get(), zorder=zorder)
            self.canvas.draw()
            self.coord_lbl.config(
                text='LL ({:.4g}, {:.4g})  UR ({:.4g}, {:.4g})'.format(ll_x, ll_y, ur_x, ur_y))
        except Exception as e:
            print('Image update error: {}'.format(e))

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------

    def _save_corners(self):
        'Write tuned corners and projection metadata to image_corners.json.'
        json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'image_corners.json')
        data = json.load(open(json_path)) if os.path.isfile(json_path) else {}
        proj = self.var_proj.get()
        key  = os.path.basename(self.image_path)
        proj_dict = {
            'type':              proj,
            'central_longitude': self.var_lon0.get(),
            'central_latitude':  self.var_lat0.get(),
        }
        active_keys = {s[0] for s in PROJ_PARAMS.get(proj, [])}
        for pk in active_keys:
            if pk in _STANDARD_PARALLELS_KEYS:
                continue
            proj_dict[pk] = self.extra_vars[pk].get()
        if 'std_par_1' in active_keys and 'std_par_2' in active_keys:
            proj_dict['standard_parallels'] = [self.extra_vars['std_par_1'].get(),
                                               self.extra_vars['std_par_2'].get()]
        data[key] = {
            'll_lon': self.var_ll_x.get(), 'll_lat': self.var_ll_y.get(),
            'ur_lon': self.var_ur_x.get(), 'ur_lat': self.var_ur_y.get(),
            'coordinates_are_geographic': proj in _GEO_PROJS,
            'projection': proj_dict,
        }
        with open(json_path, 'w') as f:
            json.dump(data, f, indent=1)
        print('Saved corners for {} to {}'.format(key, json_path))
        messagebox.showinfo('Saved', 'Corners for "{}" saved to image_corners.json'.format(key))


# ----------------------------------------------------------------------
# Startup dialogs
# ----------------------------------------------------------------------

def _startup_profile_dialog(profiles):
    'Modal dialog to choose a campaign profile; returns the selected profile dict.'
    root = tk.Tk()
    root.title('Select campaign profile')
    root.resizable(False, False)
    names  = [p['Profile'] for p in profiles]
    chosen = tk.StringVar(value=names[0])
    ttk.Label(root, text='Campaign profile (sets the basemap):').pack(padx=12, pady=(12, 4))
    om = ttk.OptionMenu(root, chosen, names[0], *names)
    om.config(width=36)
    om.pack(padx=12, pady=4)
    result = [None]
    def on_ok():
        result[0] = next(p for p in profiles if p['Profile'] == chosen.get())
        root.destroy()
    ttk.Button(root, text='OK', command=on_ok).pack(padx=12, pady=(4, 12))
    root.mainloop()
    return result[0]


def run():
    'Entry point: prompt for image and profile, then open the tuner window.'
    _dummy = tk.Tk()
    _dummy.withdraw()
    image_path = filedialog.askopenfilename(
        title='Select image to overlay',
        filetypes=[('Image files', '*.png *.jpg *.jpeg *.tif *.tiff'), ('All files', '*.*')])
    _dummy.destroy()

    if not image_path:
        print('No image selected.')
        return

    profiles_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'profiles.txt')
    profiles = ml_mod.read_prof_file(profiles_path)
    if not profiles:
        print('Could not load profiles from {}'.format(profiles_path))
        return

    profile = _startup_profile_dialog(profiles)
    if profile is None:
        print('No profile selected.')
        return

    ProjTuner(image_path, profile).root.mainloop()


if __name__ == '__main__':
    run()
