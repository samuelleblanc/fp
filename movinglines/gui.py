# gui codes to use in coordination with moving_lines software
# Copyright 2015 Samuel LeBlanc
import tkinter.simpledialog as tkSimpleDialog
import tkinter as Tk
from tkinter import ttk
try:
    from matplotlib.backends.backend_tkagg import ToolTip
except:
    from matplotlib.backends._backend_tk import ToolTip
from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk as NavigationToolbar2TkAgg
from matplotlib.backend_bases import Event
from matplotlib.image import imread
import numpy as np

class gui:
    """
    Purpose:
        Class that contains gui interactions
        makes a few buttons and compiles the functions used when buttons are clicked
        Some actual calculations are made here such as loading of files
    Inputs:
        line object from linebuilder, with connected excel_interface
    outputs:
        none, only gui and its object
        Modifies the tkinter Basemap window via calls to plotting
    Dependencies:
        tkinter
        excel_interface
        os.path
        matplotlib
        tkFileDialog
        tkSimpleDialog
        tkMessageBox
        OWSLib
    Example:
        ...
    History:
        Written: Samuel LeBlanc, 2015-08-18, NASA Ames, CA
        Modified: Samuel LeBlanc, 2015-09-02, Santa Cruz, CA
	          - added handlers for a few new buttons
		  - modified imports to be more specific
        Modified: Samuel LeBlanc, 2015-09-10, Santa Cruz, CA
	          - adding new flight path for another plane capabilities
        Modified: Samuel LeBlanc, 2015-09-15, NASA Ames
                  - added tkinter dialog classes fopr special gui interactions
                      -initial profile setting of Basemap
                      -select flights/points
                      -move points
                  - added GEOS figure adding with WMS service - not yet working
        Modified: Samuel LeBlanc, 2016-06-12, NASA Ames
                  - modified the button layout and functions. added rotate buttons and flt_module
                  - modified plotting of sza and alt vs time for nicer plots
                  - fixed load_flight
                  - added saving utilities
        Modified: Samuel LeBlanc, 2016-07-11, on plane from SFO -> WFF
                  - added remove satellite tracks button.
                  - fixed a few bugs
        Modified: Samuel LeBlanc, 2016-07-12, WFF, VA
                  - added a plot aeronet values
        Modified: Samuel LeBlanc, 2016-07-22, NASA Ames at Santa Cruz, CA
                  - made custom toolbar, with new buttons, and event call backs for refreshing when zooming or panning, back or forward.
                  - loading larger part of map to simplify panning and zooming
                  - fixed some bug reporting
                  - added figures to the flt_module selections
                  - added exchange cursor to geos selection
        Modified: Samuel LeBlanc, 2016-08-25, NASA P3, on transit between Barbados to Ascension
                  - Added point insert featurs in the addpoint dialog
        Modified: Samuel LeBlanc, 2016-08-30, Swakopmund, Namibia
                  - added force speed calculation button function handler
        MOdified: Samuel LeBlanc, 2016-08-31, Swakopmund, Namibia
                  - added plot alt vs lat
                  - added waypoints on sza and alt plots
                  - made refresh also refresh the speeds
        Modified: Samuel LeBlanc, 2020-01-13, Santa Cruz, CA
                  - added screen geometry calculator
                  - reformat of flt_module list to have mutiple columns
        Modified: Samuel LeBlanc, 2026-03-06, Santa Cruz, CA
                 - added more colors in the color cycle
        Modified: Samuel LeBlanc, v1.69, 2026-08-24, Santa Cruz, CA
                 - Added gui_annotations() method and Annotations_manager / Add_special_point_dialog classes.
        Modified: Samuel LeBlanc, 2026-10-22, Santa Cruz, CA
                 - gui_add_SUA_WMS: two-layer compositing — green for zones active within 24h (CQL time filter),
                   red (Active style) for currently active zones, composited with alpha_composite
                 - add_WMS: added select_style_str parameter to auto-select a WMS style by name
        Modified: Samuel LeBlanc, 2026-10-29, NASA Langley, VA
                 - Added multi-image switcher: _register_figure, _reflow_figure_buttons, _switch_figure,
                   _extract_time_label; compact time-chip buttons below the 'image' button let users
                   switch between multiple loaded images/MSS forecast times in radio-button fashion
        Modified: Samuel LeBlanc, 2026-10-30, NASA Langley, VA
                 - _extract_time_label now returns (short_label, time_str); short_label is the product
                   name stripped of timestamp; time_str is DD/MM HH:MM UTC
                 - _register_figure uses short_label on the chip button and attaches a ToolTip hover
                   popup showing time_str
        Modified: Samuel LeBlanc, 2026-11-01, Santa Cruz, CA
                 - _register_figure tooltip now shows full WMS layer label / filename (full_label)
                 - chip layout extended: [label] [☑ tick] [× close]
                 - Added _toggle_scrub_include, _parse_utc_hours, _update_time_scrub,
                   _on_time_scrub, _update_time_arrow for time scrubber and aircraft arrow
                 - Time scrubber (ttk.Scale) appears inside figure_buttons_frame at row=100
                   when ≥2 tick-enabled images are registered; spans min→max image UTC
                 - FancyArrowPatch color taken from self.colors[iactive]; falls back to yellow
                 - gui_rmfigure now cleans up figure_scrub_enabled and calls _update_time_scrub
        Modified: Samuel LeBlanc, 2026-11-03, Santa Cruz, CA
                 - Time scrubber is now always-present once first image is loaded (no longer
                   created/destroyed based on count); extracted creation into _ensure_scrub_widget
                 - Added _draw_time_ticks: tk.Canvas row below the ttk.Scale draws a short tick
                   line + HH:MM label at each tick-enabled image's UTC position; redraws on
                   <Configure> (resize) and whenever images are added/removed/toggled
        Modified: Samuel LeBlanc, 2026-11-03, Santa Cruz, CA
                 - Moved time scrubber (Scale, ◀/▶, tick canvas, arrow) to toolbar_with_measure;
                   gui._update_time_scrub now just delegates to self.line.tb.set_scrub_times;
                   setup_scrub(g) called from ml.py after build_buttons sets default 8-hour range
                   from first flight UTC and wires the gui reference for figure switching/colors
        Modified: Samuel LeBlanc, 2026-11-09, Santa Cruz, CA
                 - _switch_figure: per-image blit background cache (figure_bg_cache) keyed by
                   (name, view_key) eliminates full canvas.draw() on repeated switches; only the
                   first switch per image per view is slow; subsequent switches restore the cached
                   buffer and blit. Cache cleared on image add/remove; view_key auto-invalidates
                   on zoom/pan. canvas.draw_idle() replaced with synchronous canvas.draw() in the
                   slow path to ensure the bg capture is always valid.
                 - _save_map_per_image: helper that iterates figure_registry and saves a map PNG
                   per registered image (suffixed _01, _02, …); gui_savefig, gui_saveall,
                   gui_savepptx, gui_savedocx all use it so each loaded image gets its own slide
                   or PNG file. Falls back to the single _map.png when no images are registered.
                   Calls _update_time_arrow with each image's UTC time before saving so the
                   aircraft position arrow is correct in every output PNG.
                 - _update_time_arrow: replaced conditional midpoint insertion with per-leg
                   geodetic bisection (target ≤75 km segments) applied to ALL legs so the
                   interpolated position follows the great-circle path drawn by Cartopy.
                   Direction lookback reduced from 15 min to 2 min for a local tangent heading.
                 - gui_addfigure: two-field _ImageMetaDialog (button label + valid time) shown
                   after corner selection; both fields pre-populated by _extract_time_label.
                   Values passed to _register_figure via new short_override/time_override params.
        Modified: Samuel LeBlanc, 2026-11-09, Santa Cruz, CA
                 - Added Nightshade (cartopy.feature.nightshade) to the map: very light dark shading
                   (alpha=0.07) for the night side of Earth, updated whenever the time scrubber moves
                   or when the map first loads. _update_nightshade removes the old artist, adds a new
                   Nightshade for the current UTC datetime, clears figure_bg_cache so cached
                   backgrounds are regenerated with the updated shading.
        Modified: Samuel LeBlanc, 2026-11-30, Santa Cruz, CA
                 - set_scrub_times: always recomputes range from flight-track utc/cumlegt even
                   when no images are registered, so the scrub bar extent grows as waypoints are added.
                 - _update_time_arrow: loops over all flights in lb.ex_arr and draws a
                   FancyArrowPatch for each flight whose UTC range covers the scrubber time,
                   using that flight's color; falls back to ex.color if colors list is short.
        Modified: Samuel LeBlanc, 2026-12-14, Santa Cruz, CA
                 - _add_SUA_via_WFS: new method — fetches GeoJSON from FAA WFS, plots crisp vector patches
                   (green=scheduled within 120h, dark-red=active now) via cartopy add_geometries
                 - gui_add_SUA_WMS: tries WFS first, falls back to WMS raster; toggle via self.sua_use_wms=True
        Modified: Samuel LeBlanc, 2026-12-15, Santa Cruz, CA
                - _finish_polygon: delegate to line._finish_sp_polygon() so the ghost vertex is deleted
                  (not committed) and state cleanup is not duplicated.
                - gui_saveas2kml, gui_save2kml, and the Save All path now pass sp=self.line.sp to
                  save2kml so annotations are included in the KML output.
                - gui_toggle_nightshade: toggle day/night shading visibility; button label flips between
                  'Remove day/night' (grey, shading on) and 'Add day/night' (blue, shading off).
        Modified: Samuel LeBlanc, 2026-12-17, Santa Cruz, CA
                - Scrubber fast-blit: _update_time_arrow gains fast= parameter; fast=True blits arrows
                  on top of the existing cached bg without touching nightshade or calling canvas.draw().
                - _on_time_scrub uses fast=True during drag and schedules a 100 ms debounced
                  _settle_time_arrow (fast=False) that rebuilds nightshade + bg cache on settle.
                - _settle_after_id tracks the pending after() id so rapid slider moves cancel and
                  reschedule the settle rather than queuing multiple full redraws.
                - _nightshade_enabled flag added; _update_nightshade returns early when False.
                - gui_toggle_nightshade sets _nightshade_enabled to match the new artist visibility
                  so the scrubber never redraws nightshade while it is toggled off.

    """
    def __init__(self,line=None,root=None,noplt=False,debug=False):
        import tkinter as tk
        import os
        if not line:
            print('No line_builder object defined')
            return
        self.line = line
        self.line.on_data_updated = self._update_active_flightlabel
        self.flight_num = 0
        self.iactive = tk.IntVar()
        self.iactive.set(0)
        self.colors = ['red']
        self.colorcycle = ['red','blue','green','cyan','magenta','yellow','black','lightcoral','teal','darkviolet','orange','tab:red','tab:blue','tab:green','tab:cyan','tab:purple','tab:olive','tab:gray','tab:orange','tab:brown']
        self.get_geometry()
        self.geotiff_path = os.path.relpath('elevation_10KMmd_GMTEDmd.tif')
        self.pptx_point_format = '..{deltat_min} minutes from previous\n#{i:02.0f} - {utc_str} UTC, {wpname}:{Comment}'
        if not root:
            self.root = tk.Tk()
        else:
            self.root = root

        self.noplt = noplt
        self.newflight_off = True
        self.debug = debug
        self.figure_registry = {}        # name -> {label, ll_lat, ll_lon, ur_lat, ur_lon, transform}
        self.figure_button_widgets = {}  # name -> chip_frame
        self.figure_scrub_enabled = {}   # name -> bool (include in time scrubber)
        self.figure_bg_cache = {}        # name -> (bg_buffer, view_key) for fast blit switching
        try:
            self.line.line.figure.canvas.mpl_connect('home_event', self.refresh)
        except ValueError:
            print('problem with Home button')
        self.line.line.figure.canvas.mpl_connect('pan_event', self.refresh)
        self.line.line.figure.canvas.mpl_connect('zoom_event', self.refresh)
        self.line.line.figure.canvas.mpl_connect('back_event', self.refresh)
        self.line.line.figure.canvas.mpl_connect('forward_event', self.refresh)
    
    def get_geometry(self):
        """
        Workaround to get the size of the current screen in a multi-screen setup.

        Returns:
            geometry (str): The standard Tk geometry string.
                [width]x[height]+[left]+[top]
        """
        import tkinter as tk
        
        root_nul = tk.Tk()
        root_nul.update_idletasks()
        root_nul.attributes('-fullscreen', True)
        root_nul.state('iconic')
        geometry = root_nul.winfo_geometry()
        root_nul.destroy()
        w,h,l,t = map(int,geometry.replace('+','x').split('x'))
        self.width = w
        self.height = h
        self.left = l
        self.top = t
        return w,h,l,t
    
    def gui_file_select(self,ext='*',
                        ftype=[('Excel 1997-2003','*.xls'),('Excel','*.xlsx'),
                               ('Kml','*.kml'),('All files','*.*')]):
        """
        Simple gui file select program. Uses TKinter for interface, returns full path
        """
        from tkinter import Tk
        from tkinter.filedialog import askopenfilename
        from os.path import abspath
        Tk().withdraw() # we don't want a full GUI, so keep the root window from appearing
        filename = askopenfilename(defaultextension=ext,filetypes=ftype) # show an "Open" dialog box and return the path to the selected file
        if filename:
            filename = abspath(filename)
        return filename

    def gui_file_save(self,ext='*',
                      ftype=[('Excel 1997-2003','*.xls'),('Excel','*.xlsx'),
                             ('Kml','*.kml'),('All files','*.*'),('PNG','*.png')]):
        """
        Simple gui file save select program.
        Uses TKinter for interface, returns full path
        """
        from tkinter import Tk
        from tkinter.filedialog import asksaveasfilename
        from os.path import abspath
        Tk().withdraw() # we don't want a full GUI, so keep the root window from appearing
        filename = asksaveasfilename(defaultextension=ext,filetypes=ftype) # show an "Open" dialog box and return the path to the selected file
        filename = abspath(filename)
        return filename
        
    def gui_file_path(self,title='Select directory',initial_dir=None):
        """
        Simple gui file path select program.
        Uses TKinter for interface, returns full path to directory
        """
        from tkinter import Tk
        from tkinter.filedialog import askdirectory
        from os.path import abspath, curdir
        Tk().withdraw() # we don't want a full GUI, so keep the root window from appearing
        if not initial_dir:
            initial_dir = abspath(curdir)
        filepath = askdirectory(initialdir=initial_dir,title=title) # show an "Open" dialog box and return the path to the selected file
        filepath = abspath(filepath)
        return filepath

    def make_text(self):
        k = tk.Label(self.root,text='button pressed').pack()
        
    def make_pressed(self):
        self.bpressed.config(relief='sunken')
    
    
        
    def gui_saveas2kml(self):
        'Calls the save2kml excel_interface method with new filename'
        if not self.line:
            print('No line object')
            return
        filename = self.gui_file_save(ext='.kml',ftype=[('All files','*,*'),('KML','*.kml')])
        if not filename: return
        self.kmlfilename = filename
        self.line.ex.save2kml(filename=self.kmlfilename, sp=getattr(self.line, 'sp', None))

    def gui_save2kml(self):
        'Calls the save2kml excel_interface method'
        if not self.line:
            print('No line object')
            return
        if not self.kmlfilename:
            self.stopandquit()
            print('Problem with kmlfilename')
            return
        self.line.ex.save2kml(filename=self.kmlfilename, sp=getattr(self.line, 'sp', None))

    def gui_save_txt(self):
        'Calls the save2txt excel_interface method'
        if not self.line:
            print('No line object')
            return
        import tkinter.messagebox as tkMessageBox
        tkMessageBox.showwarning('Saving one flight','Saving flight path of:%s' %self.line.ex.name)
        filename = self.gui_file_save(ext='.txt',ftype=[('All files','*.*'),
                                                         ('Plain text','*.txt')])
        if not filename: return
        print('Saving Text file to :'+filename)
        self.line.ex.save2txt(filename)

    def gui_save_xl(self):
        'Calls the save2xl excel_interface method'
        if not self.line:
            print('No line object')
            return
        filename = self.gui_file_save(ext='.xlsx',ftype=[('All files','*.*'),
                                                         ('Excel 1997-2003','*.xls'),
                                                         ('Excel','*.xlsx')])
        if not filename: return
        print('Saving Excel file to :'+filename)
        self.line.ex.save2xl(filename)
        
    def gui_save_xl_pilot(self):
        'gui wrapper for calling the save2xl_for_pilots_xlswriter excel_interface method'
        try:
            from excel_interface import save2xl_for_pilots_xlswriter,save2csv_for_FOREFLIGHT_UFP
        except ModuleNotFoundError:
            from .excel_interface import save2xl_for_pilots_xlswriter,save2csv_for_FOREFLIGHT_UFP
        filename = self.gui_file_save(ext='.xlsx',ftype=[('All files','*.*'),
                                                         ('Excel 1997-2003','*.xls'),
                                                         ('Excel','*.xlsx')])
        if not filename: return
        self.line.ex.wpname = self.line.ex.get_waypoint_names(fmt=self.line.ex.p_info.get('waypoint_format','{x.name[0]}{x.datestr.split("-")[2]}{w:02d}'))
        print('Saving Pilot Excel file to :'+filename)
        save2xl_for_pilots_xlswriter(filename,self.line.ex_arr)
        self.line.ex.wb.sh.activate()
        
        for ex in self.line.ex_arr:
            save2csv_for_FOREFLIGHT_UFP(filename.split('.')[0],ex,verbose=True)

    def gui_open_xl(self):
        'Function to load a excel spreadsheet that has been previously saved'
        try:
            import excel_interface as ex
        except ModuleNotFoundError:
            from . import excel_interface as ex
        
        if not self.line:
            print('No line object')
            return
        filename = self.gui_file_select(ext='.xls',ftype=[('Excel','*.xlsx'),('All files','*.*'),
                                                         ('Excel 1997-2003','*.xls')])
        if not filename: return
        try:
            self.line.disconnect()
            self.line.ex.wb.close()
        except:
            nul = 0
        self.line.tb.set_message('Opening Excel File:'+filename)
        
        
        self.flight_num = 0
        self.iactive.set(0)
        self.line.ex_arr = ex.populate_ex_arr(filename=filename,colorcycle=self.colorcycle)
        self.line.m.ax.set_title(self.line.ex_arr[0].datestr)
        for b in self.flightselect_arr:
            b.destroy()
        for b in self.flightconfig_arr:
            b.destroy()
        for child in list(self.frame_select.winfo_children()):
            child.destroy()
        self.flightselect_arr = []
        self.flightconfig_arr = []
        self.flightlabel_arr = []
        try:
            for k in list(self.line.m.figure_under.keys()):
                k.remove()
        except:
            pass
        try:
            for s in self.sat_obj:
                s.remove()
        except:
            pass
        self.colors = []
        for i in range(len(self.line.ex_arr)):
            self.line.ex = self.line.ex_arr[i]
            self.line.onfigureenter([1]) # to force redraw and update from the newly opened excel
            self.load_flight(self.line.ex)
        try:
            try:
                import specialpoints as sp_mod
            except ModuleNotFoundError:
                from . import specialpoints as sp_mod
            self.line.sp = sp_mod.special_points(
                wb=self.line.ex_arr[0].wb,
                ax=self.line.line.axes,
                ex_arr=self.line.ex_arr,
                m=self.line.m,
                verbose=self.line.verbose)
            self.line.sp.init_seg_positions()
            self.line.sp.draw()
            if getattr(self.line, 'sp_manager', None):
                self.line.sp_manager.sp = self.line.sp
                self.line.sp_manager.refresh()
        except Exception as e:
            print('Special_points load failed: {}'.format(e))
        self.line.line.figure.canvas.draw()
        self.line.connect()
        self.flight_num = len(self.line.ex_arr)-1

    def gui_save2gpx(self):
        'Calls the save2gpx excel_interface method'
        if not self.line:
            print('No line object')
            return
        filename = self.gui_file_save(ext='.gpx',ftype=[('All files','*.*'),
                                                         ('GPX','*.gpx')])
        if not filename: return
        print('Saving GPX file to :'+filename)
        self.line.ex.save2gpx(filename)
		
    def gui_save2ict(self):
        'Calls the save2ict excel_interface method'
        if not self.line:
            print('No line object')
            return
        import tkinter.messagebox as tkMessageBox
        tkMessageBox.showwarning('Saving one flight','Saving flight path in form of ict for:%s' %self.line.ex.name)
        filepath = self.gui_file_path(title='Select directory to save ict file')
        if not filepath: return
        print('Saving ICT file to :'+filepath)
        self.line.ex.save2ict(filepath)
        
    def gui_plotalttime_cmb(self,surf_alt=True,no_extra_axes=False):
        'dummy function to call plotaltitime multi'
        return self.gui_plotalttime(surf_alt=surf_alt,no_extra_axes=no_extra_axes,multi=True)
        
    def gui_plotalttime(self,surf_alt=True,no_extra_axes=False,multi=False):
        'gui function to run the plot of alt vs. time'
        import os
        if self.noplt:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            try:
                from gui import custom_toolbar
            except ModuleNotFoundError:
                from .gui import custom_toolbar
            from matplotlib.figure import Figure
            import tkinter as tk
            root = tk.Toplevel()
            root.geometry('1000x550')
            root.wm_title('Alt vs. Time: {}'.format(self.line.ex.name))
            fig = Figure()
            canvas = FigureCanvasTkAgg(fig, master=root)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            tb = NavigationToolbar2TkAgg(canvas,root)
            tb.pack(side=tk.BOTTOM)
            tb.update()
            canvas._tkcanvas.pack(side=tk.TOP,fill=tk.BOTH,expand=1)
            ax1 = fig.add_subplot(111)
        else:
            print('Problem with loading a new figure handler')
            return
        if multi and (len(self.line.ex_arr)>1):
            # get the utc limits
            nm = 'Combined'
            surf_el_label_multi = '\nunder {}'.format(self.line.ex.name)
            root.wm_title('Alt vs. Time: {}'.format('Combined'))
            cmb,distances = self.line.calc_dist_from_each_points()
            cum2utc = cmb['utc'][0]
            coordinated_label = 'coordinated'
            for j,ex in enumerate(self.line.ex_arr):
                ax1.plot(ex.utc,ex.alt,'x-',label=ex.name,color=ex.color)
                for i,w in enumerate(ex.WP):
                    ax1.annotate('#{}'.format(w),(ex.utc[i],ex.alt[i]),color=ex.color)
                    for k in range(len(self.line.ex_arr)):
                        if not k == j and np.isfinite(distances[j][i][k]):
                            ax1.annotate('{:2.1f} km'.format(distances[j][i][k]),(ex.utc[i],ex.alt[i]-200*(k+1)*(0.5-i%2)*2),color=self.line.ex_arr[k].color,ha='center',clip_on=False,fontsize=7)
                            if distances[j][i][k]<30.0:
                                ax1.annotate('{:2.1f} km'.format(distances[j][i][k]),(ex.utc[i],ex.alt[i]-200*(k+1)*(0.5-i%2)*2),color=self.line.ex_arr[k].color,ha='center',clip_on=False,fontsize=7, weight='bold')
                                ax1.axvline(ex.utc[i]+0.02*(k+1),color=self.line.ex_arr[k].color, lw=2,linestyle=':',label=coordinated_label)
                                coordinated_label = None
            ax1.set_xlabel('UTC [Hours]')
            time = self.line.ex.utc
            sp = getattr(self.line, 'sp', None)
            if sp is not None and len(sp.lat) > 0:
                ds_label = 'Drop sondes'
                for j,ex in enumerate(self.line.ex_arr):
                    ex_cumlegt = ex.cumlegt.astype(float)
                    ex_alt     = ex.alt.astype(float)
                    for i in range(len(sp.lat)):
                        if sp.sp_type[i] == 'drop_sonde' and sp.aircraft_tab[i] == ex.name:
                            ct = float(sp.cumlegt[i])
                            alt_ds = float(np.interp(ct, ex_cumlegt, ex_alt))
                            utc_ds = ct + float(ex.utc[0])
                            ax1.plot(utc_ds, alt_ds, marker='*', color='goldenrod', ms=8, ls='none',
                                     markeredgecolor='k', markeredgewidth=0.5, zorder=50, label=ds_label)
                            ax1.annotate(sp.label[i], (utc_ds, alt_ds), fontsize=7, color='goldenrod',
                                         xytext=(4, 4), textcoords='offset points', zorder=51)
                            ax1.axvline(utc_ds,color='goldenrod', lw=2,linestyle='-')
                            ds_label = None
        else:
            ax1.plot(self.line.ex.cumlegt,self.line.ex.alt,'x-',label=self.line.ex.name)
            for i,w in enumerate(self.line.ex.WP):
                ax1.annotate('{}'.format(w),(self.line.ex.cumlegt[i],self.line.ex.alt[i]),color='r')
            cum2utc = self.line.ex.utc[0]
            nm = self.line.ex.name
            surf_el_label_multi = ''
            ax1.set_xlabel('Flight duration [Hours]')
            time = self.line.ex.cumlegt
            sp = getattr(self.line, 'sp', None)
            if sp is not None and len(sp.lat) > 0:
                ex = self.line.ex
                ds_label = 'Drop sondes'
                for i in range(len(sp.lat)):
                    if sp.sp_type[i] == 'drop_sonde' and (sp.aircraft_tab[i] == ex.name or not sp.aircraft_tab[i]):
                        ct = float(sp.cumlegt[i])
                        alt_ds = float(np.interp(ct, ex.cumlegt.astype(float), ex.alt.astype(float)))
                        ax1.plot(ct, alt_ds, marker='*', color='goldenrod', ms=8, ls='none',
                                 markeredgecolor='k', markeredgewidth=0.5, zorder=50, label=ds_label)
                        ax1.annotate(sp.label[i], (ct, alt_ds), fontsize=7, color='goldenrod',
                                     xytext=(4, 4), textcoords='offset points', zorder=51)
                        ax1.axvline(ct, color='goldenrod', lw=2, linestyle='-', alpha=0.6)
                        ds_label = None
        if surf_alt:
            try:
                try:
                    from map_interactive import get_elev
                except ModuleNotFoundError:
                    from .map_interactive import get_elev
                if not os.path.isfile(self.geotiff_path):
                    self.geotiff_path = self.gui_file_select(ext='.tif',ftype=[('All files','*.*'),
                                                             ('GeoTiff','*.tif')])
                elev,lat_new,lon_new,utcs,geotiff_path = get_elev(time,self.line.ex.lat,self.line.ex.lon,dt=60,geotiff_path=self.geotiff_path)
                ax1.fill_between(utcs,elev,0,color='tab:brown',alpha=0.3,zorder=1,label='Surface\nElevation'+surf_el_label_multi,edgecolor=None)
                self.geotiff_path = geotiff_path
            except Exception as e:
                print('Surface elevation not working'+e)
        ax1.set_title('Altitude vs time for %s on %s' %(nm,self.line.ex.datestr),y=1.08)
        fig.subplots_adjust(top=0.85,right=0.8)
        
        ax1.set_ylabel('Alt [m]')
        ax1.xaxis.tick_bottom()
        if not no_extra_axes:
            ax2 = ax1.twiny()
            ax2.xaxis.tick_top()
            if multi and (len(self.line.ex_arr)>1):
                ax2.set_xlabel('')
                ax2.set_xticks(ax1.get_xticks())
                utc_label = ['' for u in ax1.get_xticks()]
                ax2.set_xticklabels(utc_label)
            else:
                ax2.set_xlabel('UTC [Hours]')
                ax2.set_xticks(ax1.get_xticks())
                utc_label = ['%2.2f'%(u+cum2utc) for u in ax1.get_xticks()]
                ax2.set_xticklabels(utc_label)
            ax3 = ax1.twinx()
            ax3.yaxis.tick_right()
            ax3.set_ylabel('Altitude [Kft]')
            ax3.set_yticks(ax1.get_yticks())
            alt_labels = ['%2.2f'%(a*3.28084/1000.0) for a in ax1.get_yticks()]
            ax3.set_yticklabels(alt_labels)
            ax3.set_ylim(ax1.get_ylim())
        ax1.grid()
        ax1.legend(frameon=True,loc='center left', bbox_to_anchor=(1.05, 0.75))
        if self.noplt:
            canvas.draw()
            fig.canvas = canvas
        else:
            plt.figure(f1.number)

        return fig
        
    def gui_plotmss_profile(self,filename='vert_WMS.txt',hires=False):
        'function to plot the alt vs time, with the addition oif the MSS (WMS) service with under figure profiles'
        try:
            from map_interactive import alt2pres, load_WMS_file
        except ModuleNotFoundError:
            from .map_interactive import alt2pres, load_WMS_file
        fig = self.gui_plotalttime(surf_alt=False,no_extra_axes=True)
        
        #build the waypoints string
        lons,lats = self.line.ex.interp_points_for_profile()
        wp_str =  ['{:2.2f},{:2.2f},'.format(la,lons[ila]) for ila,la in list(enumerate(lats))]
        wps = ''.join(wp_str).strip(',')
        
        #get the bbox extent in pressure levels
        press = alt2pres(self.line.ex.alt)
        bbox = (201,1013.25,10,min(press)/100.0)
        
        # load the wms
        out = load_WMS_file(filename)
        arr = ['{} : {}'.format(dict['name'],dict['website']) for dict in out]
        if len(arr)>1:
            popup = Popup_list(arr,title='Select WMS server to load graphics capabilities')
            i = popup.var.get()
        else:
            i = 0
        img,label,img_leg = self.add_WMS(website=out[i]['website'],printurl=True,bbox=bbox,path=wps,hires=hires,vert_crs=True)

        try:
            xlims = fig.axes[0].get_xlim()
            ylims = fig.axes[0].get_ylim()
            if img: fig.axes[0].imshow(img,origin='upper',extent=[0,max(self.line.ex.cumlegt),0,max(self.line.ex.alt)],aspect='auto') #
            fig.canvas.draw()
            #import pdb; pdb.set_trace()
        except: 
            print('Problem addin profile figure, continuning...')
            #import pdb; pdb.set_trace()

        if label:
            try:
                fig.axes[0].text(0.0,1.03,label,transform=fig.axes[0].transAxes,clip_on=False,color='grey')
                fig.canvas.draw()
            except:
                print('Problem adding text on profile figure, continuning...')
        return fig
        
    def gui_plotaltlat(self):
        'gui function to run the plot of alt vs. latitude'
        if self.noplt:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            try:
                from gui import custom_toolbar
            except ModuleNotFoundError: 
                from .gui import custom_toolbar
            from matplotlib.figure import Figure
            import tkinter as tk
            root = tk.Toplevel()
            root.wm_title('Alt vs. Latitude: {}'.format(self.line.ex.name))
            fig = Figure()
            canvas = FigureCanvasTkAgg(fig, master=root)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            tb = NavigationToolbar2TkAgg(canvas,root)
            tb.pack(side=tk.BOTTOM)
            tb.update()
            canvas._tkcanvas.pack(side=tk.TOP,fill=tk.BOTH,expand=1)
            ax1 = fig.add_subplot(111)
        else:
            print('Problem with loading a new figure handler')
            return
        ax1.plot(self.line.ex.lat,self.line.ex.alt,'x-',label=self.line.ex.name)
        for i,w in enumerate(self.line.ex.WP):
            ax1.annotate('{}'.format(w),(self.line.ex.lat[i],self.line.ex.alt[i]),color='r')
        try:
            try:
                from map_interactive import get_elev
            except ModuleNotFoundError:
                from .map_interactive import get_elev
            elev,lat_new,lon_new,utcs,geotiff_path = get_elev(self.line.ex.cumlegt,self.line.ex.lat,self.line.ex.lon,dt=60,geotiff_path=self.geotiff_path)
            ax1.fill_between(lat_new,elev,0,color='tab:brown',alpha=0.3,zorder=1,label='Surface\nElevation',edgecolor=None)
            [ax1.fill_between([l,lat_new[i+1]],[elev[i],elev[i+1]],0,color='tab:brown',alpha=0.1,zorder=1,edgecolor=None) for i,l in list(enumerate(lat_new[:-1]))]
            self.geotiff_path = geotiff_path
        except:
            print('Surface elevation not working')
        ax1.set_title('Altitude vs. Latitude for %s on %s' %(self.line.ex.name,self.line.ex.datestr),y=1.08)
        fig.subplots_adjust(top=0.85,right=0.8)
        ax1.set_xlabel('Latitude [Degrees]')
        ax1.set_ylabel('Alt [m]')
        ax1.xaxis.tick_bottom()
        ax3 = ax1.twinx()
        ax3.yaxis.tick_right()
        ax3.set_ylabel('Altitude [Kft]')
        ax3.set_yticks(ax1.get_yticks())
        alt_labels = ['%2.2f'%(a*3.28084/1000.0) for a in ax1.get_yticks()]
        ax3.set_yticklabels(alt_labels)
        ax3.set_ylim(ax1.get_ylim())
        ax1.grid()
        ax1.legend(frameon=True,loc='center left', bbox_to_anchor=(1.05, 0.75))
        if self.noplt:
            canvas.draw()
        else:
            plt.figure(f1.number)
        return fig

    def gui_plotsza(self):
        'gui function to plot the solar zenith angle of the flight path'
        #import tkinter.messagebox as tkMessageBox
        #tkMessageBox.showwarning('Sorry','Feature not yet implemented') 
        #return 
        if not self.noplt:
             print('No figure handler, sorry will not work')
             return
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        try:
            from gui import custom_toolbar
        except ModuleNotFoundError:
            from .gui import custom_toolbar
        from matplotlib.figure import Figure
        import tkinter as tk
        root = tk.Toplevel()
        root.wm_title('Solar position vs. Time: {}'.format(self.line.ex.name))
        root.geometry('800x550')
        fig = Figure()
        canvas = FigureCanvasTkAgg(fig, master=root)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        tb = NavigationToolbar2TkAgg(canvas,root)
        tb.pack(side=tk.BOTTOM)
        tb.update()
        canvas._tkcanvas.pack(side=tk.TOP,fill=tk.BOTH,expand=1)
        ax1 = fig.add_subplot(2,1,1)
        ax1.plot(self.line.ex.cumlegt,self.line.ex.sza,'x-')
        for i,w in enumerate(self.line.ex.WP):
            ax1.annotate('{}'.format(w),(self.line.ex.cumlegt[i],self.line.ex.sza[i]),color='r')
        ax1.set_title('Solar position along flight track for %s on %s' %(self.line.ex.name,self.line.ex.datestr), y=1.18)
        fig.subplots_adjust(top=0.85)
        #ax1.set_xlabel('Flight duration [Hours]')
        ax1.set_ylabel('SZA [degree]')
        #ax1.set_xticklabels(['','','','','',''])
        ax1.grid()
        axticks = ax1.get_xticks()
        ax1_up = ax1.twiny()
        ax1_up.xaxis.tick_top()
        cum2utc = self.line.ex.utc[0]
        ax1_up.set_xticks(axticks)
        utc_label = ['%2.2f'%(u+cum2utc) for u in axticks]
        ax1_up.set_xticklabels(utc_label)
        ax1_up.set_xlabel('UTC [Hours]')
        ax2 = fig.add_subplot(2,1,2,sharex=ax1)
        ax2.plot(self.line.ex.cumlegt,self.line.ex.azi,'ok',label='Sun PP')
        ax2.plot(self.line.ex.cumlegt,[a-180 for a in self.line.ex.azi],'o',color='lightgrey',label='Sun anti-PP')
        ax2.plot(self.line.ex.cumlegt,[a+180 for a in self.line.ex.azi],'o',color='lightgrey')
        ax2.set_ylabel('Azimuth angle [degree]')
        ax2.set_xlabel('Flight duration [Hours]')
        ax2.grid()
        ax2.set_ylim(0,360)
        ax2.plot(self.line.ex.cumlegt,self.line.ex.bearing,'xr',label='{} bearing'.format(self.line.ex.name))
        box = ax1.get_position()
        ax1.set_position([box.x0, box.y0, box.width * 0.75, box.height])
        ax1_up.set_position([box.x0, box.y0, box.width * 0.75, box.height])
        box = ax2.get_position()
        ax2.set_position([box.x0, box.y0, box.width * 0.75, box.height])
        ax2.legend(frameon=True,numpoints=1,bbox_to_anchor=[1.4,0.8])
        canvas.draw()
        return fig

    def load_flight(self,ex):
        'Program to populate the arrays of multiple flights with the info of one array'
        import tkinter as tk
        self.colors.append(ex.color)
        self.line.tb.set_message('load_flight values for:%s' %ex.name)

        self._make_flight_row(self.flight_num, ex.name, ex.color)
        self.line.newline()
        self.iactive.set(self.flight_num)
        self.gui_changeflight()
        if getattr(ex, '_needs_config', False):
            self.gui_flightconfig(self.flight_num)
        self.flight_num = self.flight_num+1

    def _make_flight_row(self, flight_num, name, color):
        'Create a flight row with a radiobutton and a gear config button inside frame_select'
        import tkinter as tk
        row = tk.Frame(self.frame_select, bg='white')
        row.pack(side=tk.TOP, fill=tk.X, padx=2, pady=1)
        text_obj = tk.StringVar(value=name)
        rb = tk.Radiobutton(self.root, textvariable=text_obj, fg=color,
                            variable=self.iactive, value=flight_num,
                            indicatoron=0, command=self.gui_changeflight, bg='white')
        rb.pack(in_=row, side=tk.LEFT, padx=2, pady=2, fill=tk.BOTH, expand=True)
        gear = tk.Button(self.root, text='...', padx=2, pady=0, borderwidth=1,
                         font=('TkDefaultFont', 9, 'bold'),
                         command=lambda i=flight_num: self.gui_flightconfig(i))
        gear.pack(in_=row, side=tk.RIGHT, padx=2, pady=2)
        gear.config(fg=color)
        self.flightselect_arr.append(rb)
        self.flightconfig_arr.append(gear)
        self.flightlabel_arr.append(text_obj)
        return row

    def gui_flightconfig(self, i):
        'Open a configuration dialog for flight path index i'
        import tkinter as tk
        from tkinter import ttk, colorchooser
        try:
            from ml import read_prof_file, platform_filename
        except ModuleNotFoundError:
            from .ml import read_prof_file, platform_filename

        ex = self.line.ex_arr[i]
        try:
            platforms = read_prof_file(platform_filename)
        except Exception:
            platforms = []
        platform_names = [p['Platform'] for p in platforms]

        dlg = tk.Toplevel(self.root)
        dlg.title('Configure: {}'.format(ex.name))
        dlg.grab_set()
        dlg.resizable(False, False)

        tk.Label(dlg, text='Flight name:').grid(row=0, column=0, sticky='w', padx=8, pady=4)
        name_var = tk.StringVar(value=ex.name)
        ttk.Entry(dlg, textvariable=name_var, width=22).grid(row=0, column=1, sticky='w', padx=8, pady=4)

        tk.Label(dlg, text='Aircraft platform:').grid(row=1, column=0, sticky='w', padx=8, pady=4)
        platform_var = tk.StringVar(value=ex.platform or '')
        plat_cb = ttk.Combobox(dlg, textvariable=platform_var, values=platform_names,
                               state='readonly', width=18)
        plat_cb.grid(row=1, column=1, sticky='w', padx=8, pady=4)

        color_var = tk.StringVar(value=ex.color)
        tk.Label(dlg, text='Flight color:').grid(row=2, column=0, sticky='w', padx=8, pady=4)
        color_btn = tk.Button(dlg, bg=ex.color, width=4,
                              command=lambda: _pick_color())
        color_btn.grid(row=2, column=1, sticky='w', padx=8, pady=4)

        ALL_FORMATS = ['foreflight', 'ufp', 'er2', 'honeywell', 'rdme']
        current_fmts = ex.p_info.get('preferred_file_format', ['foreflight'])
        fmt_vars = {f: tk.BooleanVar(value=f in current_fmts) for f in ALL_FORMATS}
        tk.Label(dlg, text='Output formats:').grid(row=3, column=0, sticky='nw', padx=8, pady=4)
        fmt_frame = ttk.Frame(dlg)
        fmt_frame.grid(row=3, column=1, sticky='w', padx=8, pady=4)
        for f in ALL_FORMATS:
            ttk.Checkbutton(fmt_frame, text=f, variable=fmt_vars[f]).pack(anchor='w')

        FIELDS = [
            ('max_alt',                'Cruise altitude (m)',          4),
            ('base_speed',             'Base speed (m/s)',             5),
            ('max_speed',              'Max speed (m/s)',              6),
            ('speed_per_alt',          'Speed per alt (m/s per m)',    7),
            ('descent_speed_decrease', 'Descent speed decrease (m/s)', 8),
            ('turn_bank_angle',        'Bank angle (deg)',             9),
            ('climb_vert_speed',       'Climb vert speed (m/s)',      10),
            ('descent_vert_speed',     'Descent vert speed (m/s)',    11),
        ]
        field_vars = {}
        for key, label, row in FIELDS:
            tk.Label(dlg, text=label + ':').grid(row=row, column=0, sticky='w', padx=8, pady=2)
            var = tk.StringVar(value=str(ex.p_info.get(key, '')))
            field_vars[key] = var
            ttk.Entry(dlg, textvariable=var, width=14).grid(row=row, column=1, sticky='w', padx=8, pady=2)

        def _fill_from_platform(*_):
            pname = platform_var.get()
            for p in platforms:
                if p['Platform'] == pname:
                    for key, _, _ in FIELDS:
                        if key in p:
                            field_vars[key].set(str(p[key]))
                    break

        platform_var.trace_add('write', _fill_from_platform)

        def _pick_color():
            result = colorchooser.askcolor(color=color_var.get(), parent=dlg,
                                           title='Choose flight color')
            if result[1]:
                color_var.set(result[1])
                color_btn.config(bg=result[1])

        def _apply():
            new_name = name_var.get().strip() or ex.name
            if new_name != ex.name:
                ex.name = new_name
                self.flightlabel_arr[i].set(new_name)
                #self.flightselect_arr[i].config(text=new_name)
                try:
                    ex.wb.sh.name = new_name[:31]
                except Exception:
                    pass
                dlg.title('Configure: {}'.format(new_name))
            for key, _, _ in FIELDS:
                try:
                    ex.p_info[key] = float(field_vars[key].get())
                except ValueError:
                    pass
            ex.p_info['preferred_file_format'] = [f for f, v in fmt_vars.items() if v.get()]
            ex.platform = platform_var.get()
            ex.pilot_format = ex.p_info.get('pilot_format', ex.pilot_format)
            new_color = color_var.get()
            ex.color = new_color
            self.colors[i] = new_color
            self.flightselect_arr[i].config(fg=new_color)
            self.flightconfig_arr[i].config(fg=new_color)
            ex.calculate()
            self.flightlabel_arr[i].set(f"{ex.name}    -    {ex.cumlegt[-1]:2.1f}h, {ex.cumdist_nm[-1]:4.0f}Nmi")
            try:
                ex.write_to_excel()
            except Exception:
                pass
            if self.iactive.get() == i:
                self.line.colorme(self.colors[i])
                self.line.update_labels(nodraw=False, updatexys=True)
                self.line.get_bg()
            dlg.destroy()

        btn_frame = ttk.Frame(dlg)
        btn_frame.grid(row=12, column=0, columnspan=2, pady=8)
        ttk.Button(btn_frame, text='Apply', command=_apply).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text='Cancel', command=dlg.destroy).pack(side=tk.LEFT, padx=4)

    def gui_newflight(self):
        'Program to call and create a new excel spreadsheet'
        import tkinter.simpledialog as tkSimpleDialog
        import tkinter.messagebox as tkMessageBox
        try:
            import excel_interface as ex
        except ModuleNotFoundError:
            from . import excel_interface as ex
        
        import tkinter as tk
        if self.newflight_off:
            tkMessageBox.showwarning('Sorry','Feature not yet implemented')
            return
        
        newname = tkSimpleDialog.askstring('New flight path',
                                           'New flight path name:')
        if not newname:
            print('Cancelled')
            return
        self.flight_num = self.flight_num+1
        self.colors.append(self.colorcycle[self.flight_num])
        self._make_flight_row(self.flight_num, newname, self.colorcycle[self.flight_num])
        print('adding flight path to date: %s' %self.line.ex.datestr)
        self.line.ex_arr.append(ex.dict_position(datestr=self.line.ex.datestr,
                                                 name=newname,
                                                 newsheetonly=True,
                                                 sheet_num=self.flight_num,
                                                 color=self.colorcycle[self.flight_num],
                                                 lon0=self.line.ex.lon[0],lat0=self.line.ex.lat[0],
                                                 UTC_start=self.line.ex.utc[0],
                                                 UTC_conversion=self.line.ex.UTC_conversion,
                                                 alt0=self.line.ex.alt[0],version=self.line.ex.__version__,campaign=self.line.ex.campaign))
        self.line.newline()
        self.iactive.set(self.flight_num)
        self.gui_changeflight()
        if getattr(self.line.ex_arr[self.flight_num], '_needs_config', False):
            self.gui_flightconfig(self.flight_num)

    def gui_removeflight(self):
        'Program to call and remove a flight path from the plotting'
        import tkinter.simpledialog as tkSimpleDialog
        import tkinter.messagebox as tkMessageBox
        tkMessageBox.showwarning('Sorry','Feature not yet implemented')
        return
        try:
            import excel_interface as ex
        except ModuleNotFoundError:
            from . import excel_interface as ex
        import tkinter as tk
        try:
            from gui import Select_flights
        except ModuleNotFoundError:
            from .gui import Select_flights
        self.name_arr = []
        for x in self.line.ex_arr:
            self.name_arr.append(x)
        flights = Select_flights(self.name_arr,title='Delete Flights',Text='Choose flights to delete')
        for i,val in enumerate(flights.result):
            if val:
                name2del = self.line.ex_arr[i].name
                self.flightselect_arr[i].destroy()
                for i in range(i,len(self.flightselect_arr)):
                    self.flightselect_arr[i].configure({'value':i-1})
                self.flightselect_arr[i].remove()
                self.line.removeline(i)
                self.line.ex_arr[i].exremove()
                self.line.ex_arr[i].remove()
    
    def gui_changeflight(self):
        'method to switch out the active flight path that is used'
        if self.newflight_off:
            import tkinter.messagebox as tkMessageBox
            tkMessageBox.showwarning('Sorry','Feature not yet implemented')
            return
        self.flightselect_arr[self.iactive.get()].select()
        self.line.iactive = self.iactive.get()
        self.line.ex = self.line.ex_arr[self.iactive.get()]
        self.line.makegrey()
        self.line.line = self.line.line_arr[self.iactive.get()]
        self.line.ex.switchsheet(self.iactive.get())
        self.line.colorme(self.colors[self.iactive.get()])
        self.line.update_labels(nodraw=False,updatexys=True)
        self.line.get_bg()
        
    def gui_savefig(self):
        'gui program to save the current figure as png; iterates registered images if any'
        from os import path
        if not self.line:
            print('No line object')
            return
        filename = self.gui_file_save(ext='.png',ftype=[('PNG','*.png')])
        if not filename: return
        legend,grey_index = self.prep_mapsave()
        if type(self.line.line) is list:
            lin = self.line.line[0]
        else:
            lin = self.line.line
        self._save_map_per_image(lin, path.splitext(filename)[0])
        self.return_map(legend,grey_index)
        
    def prep_mapsave(self):
        'Method to prepare the map to be saved, adds a legend and colors each line'
        leg_items = []
        i_grey = []
        line_list = []
        line_start = self.line.line
        for i,b in enumerate(self.flightselect_arr):
            leg_items.append(b.config('text')[-1])
            self.line.line = self.line.line_arr[i]
            self.line.colorme(self.colors[i])
            line_list.append(self.line.line)
            if i!=self.line.iactive:
                i_grey.append(i)
        if i>3: 
            ncol=2
        else: ncol=1
        leg = self.line.m.ax.legend(line_list,leg_items,loc='lower right',bbox_to_anchor=(1.0,-0.3),ncol=ncol)
        self.line.line = line_start
        return leg,i_grey
        
    def return_map(self,leg,i_grey):
        'function to return the map to normal, greying the lines, and removing the legend'
        line_start = self.line.line
        for i in i_grey:
            self.line.line = self.line.line_arr[i]
            self.line.makegrey()
        self.line.line = line_start
        leg.remove()

    def _save_map_per_image(self, lin, base_path):
        '''Save map figure for each registered image; base_path has no extension.
        If no images are registered saves base_path.png; otherwise saves base_path_01.png,
        base_path_02.png, … (one per figure_registry entry) then restores the original image.
        The time arrow is updated to each image's UTC time before saving.
        Returns list of (png_path, slide_title) tuples.'''
        if not self.figure_registry:
            p = base_path + '.png'
            print('Saving figure file to: ' + p)
            lin.figure.savefig(p, dpi=600, transparent=False)
            return [(p, 'Map of flight paths')]
        try:
            fu = self.line.m.figure_under
            orig = next((n for n in self.figure_registry if fu.get(n) and fu[n].get_visible()), None)
        except Exception:
            orig = None
        results = []
        for i, (name, info) in enumerate(self.figure_registry.items()):
            self._switch_figure(name)
            utc_h = self._parse_utc_hours(info.get('time_str', ''))
            if utc_h is not None:
                try: self.line.tb._update_time_arrow(utc_h)
                except Exception as e: print('Arrow update failed for {}: {}'.format(name, e))
            p = '{}_{:02d}.png'.format(base_path, i + 1)
            print('Saving figure file to: ' + p)
            lin.figure.savefig(p, dpi=600, transparent=False)
            results.append((p, 'Map: {}'.format(info.get('label', name))))
        if orig:
            self._switch_figure(orig)
        # Restore arrow to current scrubber position so stale save arrows don't persist
        try: self.line.tb._update_time_arrow(float(self.line.tb._scrub_var.get()))
        except Exception: pass
        return results

    def gui_saveall(self):
        'gui program to run through and save all the file formats, without verbosity, for use in distribution'
        from os import path
        try:
            from excel_interface import save2xl_for_pilots_xlswriter, save2csv_for_FOREFLIGHT_UFP
        except ModuleNotFoundError:
            from .excel_interface import save2xl_for_pilots_xlswriter, save2csv_for_FOREFLIGHT_UFP
        try:
            from write_utils import create_generic_pptx
        except ModuleNotFoundError:
            from .write_utils import create_generic_pptx
        import tkinter.messagebox as tkMessageBox
        slides = []
        #slides (list of dict): Each dictionary represents a slide.
        #    - For text content: {"text": "Your slide content"}
        #    - For image content: {"image_path": "path/to/image.jpg"}
        #    - For bulelts content: {"bulelts":["bulelt1","bullet 2"]}
        #    - For multiple images: {"multiple_images":["path/to/image1.jpg"]}
        #    - For title of slide : {"title":"Your slide title"}
        filename = self.gui_file_save(ext='*',ftype=[('Excel','*.xlsx')])
        if not filename:
            tkMessageBox.showwarning('Cancelled','Saving all files cancelled')
            return
        f_name,_ = path.splitext(filename)
        print('Saving Excel file to :'+f_name+'.xlsx')
        try:
            self.line.ex.save2xl(f_name+'.xlsx')
        except:
            tkMessageBox.showwarning('Excel not saved','Error in saving excel file: {}'.format(f_name+'.xlsx'))
        print('Saving Excel file for pilots to :'+f_name+'_for_pilots.xlsx')
        try:
            save2xl_for_pilots_xlswriter(f_name+'_for_pilots.xlsx',self.line.ex_arr)
        except Exception as ie:
            tkMessageBox.showwarning('Excel not saved','Error in saving excel pilot file: {} \n error:{}'.format(f_name+'_for_pilots.xlsx',ie))
        try:
            self.line.ex.wpname = self.line.ex.get_waypoint_names(fmt=self.line.ex.p_info.get('waypoint_format','{x.name[0]}{x.datestr.split("-")[2]}{w:02d}'))
            self.line.ex.wb.sh.activate()
            for ex in self.line.ex_arr:
                save2csv_for_FOREFLIGHT_UFP(f_name+'_for_pilots',ex,verbose=True)
        except Exception as ef:
            tkMessageBox.showwarning('Issue saving pilot versions','Error with pilot versions saving: {}'.format(ef))
        try:
            self.line.ex.wb.set_current()
        except:
            print('** Error returning to spreadsheet set, please refresh after saving **')
            #tkMessageBox.showwarning('Unable to close for_pilots spreadsheet, please close manually')
        if type(self.line.line) is list:
            lin = self.line.line[0]
        else:
            lin = self.line.line
        legend,grey_index = self.prep_mapsave()
        for map_path, map_title in self._save_map_per_image(lin, f_name+'_map'):
            slides.append(dict(title=map_title, image_path=map_path))
        #save combined plot
        try:
            fig = self.gui_plotalttime_cmb()
            print('Saving the Alt vs time plot at:'+f_name+'_alt_{}.png'.format('combined'))
            fig.savefig(f_name+'_alt_{}.png'.format('combined'),dpi=600,transparent=False)
            slides.append(dict(title='Combined Altitude flight paths',image_path=f_name+'_alt_{}.png'.format('combined')))
        except:
            print('Issue saving the Alt vs time plot at:'+f_name+'_alt_{}.png'.format('combined'))

        # go through each flight path
        names = [x.name for x in self.line.ex_arr]
        subtitle = ''
        cmb,distances = self.line.calc_dist_from_each_points()
        for i,x in enumerate(self.line.ex_arr):
            self.iactive.set(i)
            self.gui_changeflight()
            print('Saving Text file to :'+f_name+'_{}.txt'.format(x.name))
            self.line.ex.save2txt(f_name+'_{}.txt'.format(x.name))
            print('Saving ICT file to :'+path.dirname(f_name))
            self.line.ex.save2ict(path.dirname(f_name))
            print('Generating the figures for {}'.format(x.name))
            fig = self.gui_plotalttime()
            print('Saving the Alt vs time plot at:'+f_name+'_alt_{}.png'.format(x.name))
            fig.savefig(f_name+'_alt_{}.png'.format(x.name),dpi=600,transparent=False)
            fig = self.gui_plotsza()
            print('Saving the SZA vs time plot at:'+f_name+'_sza_{}.png'.format(x.name))
            fig.savefig(f_name+'_sza_{}.png'.format(x.name),dpi=600,transparent=False)
            fig = self.gui_plotaltlat()
            print('Saving the Alt vs Latitude plot at:'+f_name+'_alt_lat_{}.png'.format(x.name))
            fig.savefig(f_name+'_alt_lat_{}.png'.format(x.name),dpi=600,transparent=False)

            sp_arg = getattr(self.line, 'sp', None)
            labels,main_points = x.get_main_points(combined_distances=distances[i], combined_utc=cmb,combined_names=names,fmt=self.pptx_point_format,sp=sp_arg)
            table = [[mpt['i'],mpt['utc_str'],mpt['wpname'],mpt['deltat_min'],mpt['Comment']] for mpt in main_points]
            table.insert(0,['WP #','UTC [H]','WP Name','Time delta [minutes]','Comments'])
            float_to_hh_mm = lambda float_hours: '{:02d}:{:02d}'.format(int(float_hours), int((float_hours - int(float_hours)) * 60))
            slides.append(dict(title='{}: Take-off {} UTC-> landing {} UTC\nflight time {:2.2}h {:4.0f} Nmi'.format(x.name,\
                               float_to_hh_mm(x.utc[0]),float_to_hh_mm(x.utc[-1]),x.cumlegt[-1],x.cumdist_nm[-1]),image_path=f_name+'_alt_{}.png'.format(x.name),
                               table=table,text='Some important points'))
            slides.append(dict(title='{}'.format(x.name),multiple_images=[f_name+'_sza_{}.png'.format(x.name),f_name+'_alt_lat_{}.png'.format(x.name)]))
            subtitle += '{}({:2.1f}h T/O@{}UTC {:4.0f} Nmi) '.format(x.name,x.cumlegt[-1],float_to_hh_mm(x.utc[0]),x.cumdist_nm[-1])
        # Add annotations summary slide if special points are defined
        sp = getattr(self.line, 'sp', None)
        if sp and len(sp.lat) > 0:
            ann_table = [['Type', 'Label', 'Aircraft', 'UTC [hh:mm]', 'Lat', 'Lon', 'Comment']]
            for k in range(len(sp.lat)):
                comment_k = sp.comments[k] if k < len(sp.comments) else ''
                ann_table.append([
                    sp.sp_type[k], sp.label[k], sp.aircraft_tab[k],
                    sp._decimal_to_hhmm(float(sp.cumlegt[k])),
                    '{:.4f}'.format(float(sp.lat[k])), '{:.4f}'.format(float(sp.lon[k])),
                    comment_k
                ])
            slides.append(dict(title='Annotations Summary (Drop Sondes & Special Points)', table=ann_table))
        print('Saving kml file to :'+f_name+'.kml')
        self.kmlfilename = f_name+'.kml'
        self.line.ex.save2kml(filename=self.kmlfilename, sp=getattr(self.line, 'sp', None))
        self.return_map(legend,grey_index)
        
        #now save all the figures onto at common powerpoint
        try:
            nul,file_name = path.split(f_name)
            create_generic_pptx(slides,f_name+'.pptx', title="Flight plan for {}\n{} \n {}".format(self.line.ex.datestr,file_name,subtitle),
                                subtitle='Objectives:\n   -\n   -\n   -')
        except Exception as ie:
            tkMessageBox.showwarning('Powerpoint slide saving failed.','Error saving powerpoint.\n{}'.format(ie))
            print('powerpoint slide saving failed. Error:  {}'.format(ie))
       
    def gui_savepptx(self):
        'gui program to run through and save all the figures, and makes a powerpoint presentation'
        from os import path
        try:
            from write_utils import create_generic_pptx
        except ModuleNotFoundError:
            from .write_utils import create_generic_pptx
        import tkinter.messagebox as tkMessageBox
        slides = []
        #slides (list of dict): Each dictionary represents a slide.
        #    - For text content: {"text": "Your slide content"}
        #    - For image content: {"image_path": "path/to/image.jpg"}
        #    - For bulelts content: {"bulelts":["bulelt1","bullet 2"]}
        #    - For multiple images: {"multiple_images":["path/to/image1.jpg"]}
        #    - For title of slide : {"title":"Your slide title"}
        filename = self.gui_file_save(ext='*',ftype=[('PowerPoint','*.pptx')])
        if not filename:
            tkMessageBox.showwarning('Cancelled','Saving all files cancelled')
            return
        f_name,_ = path.splitext(filename)
        slides = []
        if type(self.line.line) is list:
            lin = self.line.line[0]
        else:
            lin = self.line.line
        legend,grey_index = self.prep_mapsave()
        for map_path, map_title in self._save_map_per_image(lin, f_name+'_map'):
            slides.append(dict(title=map_title, image_path=map_path))
        #save combined plot
        try:
            fig = self.gui_plotalttime_cmb()
            print('Saving the Alt vs time plot at:'+f_name+'_alt_{}.png'.format('combined'))
            fig.savefig(f_name+'_alt_{}.png'.format('combined'),dpi=600,transparent=False)
            slides.append(dict(title='Combined Altitude flight paths',image_path=f_name+'_alt_{}.png'.format('combined')))
        except:
            print('Issue saving the Alt vs time plot at:'+f_name+'_alt_{}.png'.format('combined'))

        # go through each flight path
        names = [x.name for x in self.line.ex_arr]
        subtitle = ''
        cmb,distances = self.line.calc_dist_from_each_points()
        for i,x in enumerate(self.line.ex_arr):
            self.iactive.set(i)
            self.gui_changeflight()
            print('Generating the figures for {}'.format(x.name))
            fig = self.gui_plotalttime()
            print('Saving the Alt vs time plot at:'+f_name+'_alt_{}.png'.format(x.name))
            fig.savefig(f_name+'_alt_{}.png'.format(x.name),dpi=600,transparent=False)
            fig = self.gui_plotsza()
            print('Saving the SZA vs time plot at:'+f_name+'_sza_{}.png'.format(x.name))
            fig.savefig(f_name+'_sza_{}.png'.format(x.name),dpi=600,transparent=False)
            fig = self.gui_plotaltlat()
            print('Saving the Alt vs Latitude plot at:'+f_name+'_alt_lat_{}.png'.format(x.name))
            fig.savefig(f_name+'_alt_lat_{}.png'.format(x.name),dpi=600,transparent=False)
            sp_arg2 = getattr(self.line, 'sp', None)
            labels,main_points = x.get_main_points(combined_distances=distances[i], combined_utc=cmb,combined_names=names,fmt=self.pptx_point_format,sp=sp_arg2)
            table = [[mpt['i'],mpt['utc_str'],mpt['wpname'],mpt['deltat_min'],mpt['Comment']] for mpt in main_points]
            table.insert(0,['WP #','UTC [H]','WP Name','Time delta [minutes]','Comments'])
            float_to_hh_mm = lambda float_hours: '{:02d}:{:02d}'.format(int(float_hours), int((float_hours - int(float_hours)) * 60))
            slides.append(dict(title='{}: Take-off {} UTC-> landing {} UTC\nflight time {:2.2}h '.format(x.name,float_to_hh_mm(x.utc[0]),float_to_hh_mm(x.utc[-1]),x.cumlegt[-1]),image_path=f_name+'_alt_{}.png'.format(x.name),
                               table=table,text='Some important points'))
            slides.append(dict(title='Info for: {}'.format(x.name),multiple_images=[f_name+'_sza_{}.png'.format(x.name),f_name+'_alt_lat_{}.png'.format(x.name)]))
            subtitle += '{}({:2.2f}h T/O@{}UTC) '.format(x.name,x.cumlegt[-1],float_to_hh_mm(x.utc[0]))
        # Add annotations summary slide if special points are defined
        sp2 = getattr(self.line, 'sp', None)
        if sp2 and len(sp2.lat) > 0:
            ann_table2 = [['Type', 'Label', 'Aircraft', 'UTC [hh:mm]', 'Lat', 'Lon', 'Comment']]
            for k in range(len(sp2.lat)):
                comment_k = sp2.comments[k] if k < len(sp2.comments) else ''
                ann_table2.append([
                    sp2.sp_type[k], sp2.label[k], sp2.aircraft_tab[k],
                    sp2._decimal_to_hhmm(float(sp2.cumlegt[k])),
                    '{:.4f}'.format(float(sp2.lat[k])), '{:.4f}'.format(float(sp2.lon[k])),
                    comment_k
                ])
            slides.append(dict(title='Annotations Summary (Drop Sondes & Special Points)', table=ann_table2))
        self.return_map(legend,grey_index)

        #now save all the figures onto at common powerpoint
        try:
            nul,file_name = path.split(f_name)
            n_ds = sum(1 for k in range(len(sp2.lat)) if sp2.sp_type[k] == 'drop_sonde') if sp2 else 0
            pptx_subtitle = 'Objectives:\n   -\n   -\n   -'
            if n_ds > 0:
                pptx_subtitle += '\n\nDrop sondes planned: {:d}'.format(n_ds)
            create_generic_pptx(slides,f_name+'.pptx', title="Flight plan for {}\n{} \n {}".format(self.line.ex.datestr,file_name,subtitle),
                                subtitle=pptx_subtitle)
        except Exception as ie:
            tkMessageBox.showwarning('Powerpoint slide saving failed.','Error saving powerpoint.\n{}'.format(ie))
            print('powerpoint slide saving failed. Error:  {}'.format(ie))
            
    def gui_savedocx(self):
        """
        GUI program to save all relevant figures and create a Word flight-plan
        document with placeholders for text sections.
        """
        from os import path
        import tkinter.messagebox as tkMessageBox
        from datetime import datetime

        try:
            from write_utils import create_intended_flightplan_docx
        except ModuleNotFoundError:
            from .write_utils import create_intended_flightplan_docx

        # ask user for output filename
        filename = self.gui_file_save(ext='*', ftype=[('Word document', '*.docx')])
        if not filename:
            tkMessageBox.showwarning('Cancelled', 'Saving DOCX cancelled')
            return
        f_name, _ = path.splitext(filename)

        # --- prepare map and combined plots (same as gui_savepptx) ---
        print('Saving figure file to :' + f_name + '_map.png')
        figures = []
        if isinstance(self.line.line, list):
            lin = self.line.line[0]
        else:
            lin = self.line.line

        # save map (one PNG per registered image, or single _map.png if none)
        legend, grey_index = self.prep_mapsave()
        for map_path, map_title in self._save_map_per_image(lin, f_name + '_map'):
            figures.append(dict(path=map_path, caption=map_title + '.', section='intro'))

        # combined altitude vs time plot
        try:
            fig = self.gui_plotalttime_cmb()
            cmb_alt_path = f_name + '_alt_combined.png'
            print('Saving the Alt vs time plot at:' + cmb_alt_path)
            fig.savefig(cmb_alt_path, dpi=600, transparent=False)
            figures.append(dict(path=cmb_alt_path,
                caption="FIG. 2. Combined altitude flight paths.",section="intro"))
        except Exception as e:
            print('Issue saving the Alt vs time combined plot at:' +
                  f_name + '_alt_combined.png')
            print('Error:', e)

        names = [x.name for x in self.line.ex_arr]
        cmb, distances = self.line.calc_dist_from_each_points()

        # for computing global times
        all_takeoff_utc = []
        all_landing_utc = []

        # collect all main_points keyed by global waypoint index
        all_points_by_idx = {}
        float_to_hh_mm = lambda float_hours: '{:02d}:{:02d}'.format(int(float_hours), int((float_hours - int(float_hours)) * 60))


        for i, x in enumerate(self.line.ex_arr):
            self.iactive.set(i)
            self.gui_changeflight()
            print('Generating the figures for {}'.format(x.name))

            # store global times for key_info
            if len(x.utc) > 0:
                all_takeoff_utc.append(x.utc[0])
                all_landing_utc.append(x.utc[-1])

            # main points for global WP table
            try:
                labels, main_points = x.get_main_points(
                    combined_distances=distances[i],
                    combined_utc=cmb,
                    combined_names=names,
                    fmt=self.pptx_point_format,
                )
            except Exception as e:
                print('Issue getting main_points for {}: {}'.format(x.name, e))
                main_points = []

            for mpt in main_points:
                idx = mpt.get('i')
                if idx is None:
                    continue
                # keep first occurrence if duplicates
                all_points_by_idx.setdefault(idx, mpt)

        # restore map view
        self.return_map(legend, grey_index)

        # --- build global WP table ---
        wp_table = []
        if all_points_by_idx:
            header = ['WP #', 'UTC [H]', 'WP Name',
                      'Time delta [minutes]', 'Comments']
            wp_table.append(header)
            for idx in sorted(all_points_by_idx.keys()):
                mpt = all_points_by_idx[idx]
                wp_table.append([
                    mpt.get('i', ''),
                    mpt.get('utc_str', ''),
                    mpt.get('wpname', ''),
                    mpt.get('deltat_min', ''),
                    mpt.get('Comment', ''),
                ])

        # --- compute key_info (takeoff / landing / total time) ---
        key_info = {}
        if all_takeoff_utc and all_landing_utc:
            t0 = min(all_takeoff_utc)
            t1 = max(all_landing_utc)
            total_hours = float(t1 - t0)
            key_info['Take off time'] = f"{float_to_hh_mm(t0)} UTC"
            key_info['Landing time'] = f"{float_to_hh_mm(t1)} UTC"
            # convert total_hours to H h MM min
            th = int(total_hours)
            tm = int(round((total_hours - th) * 60))
            if tm == 60:
                th += 1
                tm = 0
            key_info['Total flight time'] = f"{th} h {tm:02d} min"

        # you can add more fields as placeholders if you like:
            #key_info['Satellite overpasses'] = '<to be filled>'
            sp_doc = getattr(self.line, 'sp', None)
            n_ds_doc = sum(1 for k in range(len(sp_doc.lat)) if sp_doc.sp_type[k] == 'drop_sonde') if sp_doc else 0
            key_info['Number of dropsondes'] = str(n_ds_doc) if n_ds_doc > 0 else '<to be filled>'
            key_info['Flight level'] = f'FL{x.alt_kft[1]:03.0f} / {x.alt_kft[1]*1000:5.0f} ft / {x.alt[1]:5.0f} m'

        # --- text blocks: let the function insert red placeholders ---
        text_blocks = [
            {"section": "intro", "text": None},
            {"section": "possible_adjustments", "text": None},
            {"section": "satellite", "text": None},
            {"section": "modeled", "text": None},
            {
                "section": "summary_altitudes",
                "text": None,
                "placeholder_label": "PLACEHOLDER – ADD SUMMARY OF ALTITUDES",
            },
            {
                "section": "outlook",
                "text": None,
                "placeholder_label": "PLACEHOLDER – ADD OUTLOOK FOR NEXT FLIGHT",
            },
        ]

        # --- title block metadata ---
        # date_str: whatever you store in self.line.ex.datestr, fall back to placeholder
        try:
            date_str = self.line.ex.datestr
        except Exception:
            date_str = "<DATE>"

        # prepared date: today in a simple format
        prepared_str = datetime.utcnow().strftime("prepared %d %B %Y")

        # authors: leave blank so they can fill in
        authors = ["Lead Science: <ADD here>", "Mission Scientists: <Add names here>", "Forecasters: <Add names here>"]  # or ["<AUTHOR 1>", "<AUTHOR 2>"]

        # title: generic, user can edit
        doc_title = f"Intended Flight Plan – {date_str}"

        # --- create the DOCX ---
        try:
            create_intended_flightplan_docx(
                f_name + '.docx',
                title=doc_title,
                date_str=date_str,
                authors=authors,
                prepared_str=prepared_str,
                text_blocks=text_blocks,
                figures=figures,
                key_info=key_info,
                wp_table=wp_table,
            )
            tkMessageBox.showinfo(
                'DOCX saved',
                f'Word flight plan saved as:\n{f_name}.docx'
            )
        except Exception as ie:
            tkMessageBox.showwarning(
                'Word document saving failed.',
                'Error saving Word document.\n{}'.format(ie)
            )
            print('Word document saving failed. Error: {}'.format(ie))
   
       
    def stopandquit(self):
        'function to force a stop and quit the mainloop, future with exit of python'
        self.root.quit()
        self.root.destroy()
        self.line.ex.wb.close()
        #import sys
        #sys.exit()

    def _update_active_flightlabel(self):
        'Update the radiobutton label for the currently active flight with its total time and distance'
        i = self.iactive.get()
        if i < len(self.flightlabel_arr) and i < len(self.line.ex_arr):
            ex = self.line.ex_arr[i]
            self.flightlabel_arr[i].set(f"{ex.name}    -    {ex.cumlegt[-1]:2.1f}h, {ex.cumdist_nm[-1]:4.0f}Nmi")

    def refresh(self,*arg,**karg):
        'function to force a refresh of the plotting window'
        self.line.onfigureenter([1])
        self.refresh_speed()
        #self.line.redraw_pars_mers()
        self.line.get_bg(redraw=True)
        
    def refresh_nospeed(self,*arg,**karg):
        'function to force a refresh of the plotting window'
        self.line.onfigureenter([1])
        #self.line.redraw_pars_mers()
        self.line.get_bg(redraw=True)
        
    def refresh_speed(self):
        ' function to force a refresh on the speed calculations'
        print('Recalculating the speed at each waypoint for {}'.format(self.line.ex.name))
        self.line.ex.force_calcspeed()
        self.line.ex.write_to_excel()
        self.line.ex.calculate()
        self.line.ex.write_to_excel()
    
    def make_gui(self):
        """
        make the gui with buttons
        """
        import tkinter as tk
        self.bopenfile = tk.Button(self.root,text='Open Excel file',
                                   command=self.gui_open_xl)
        self.bsavexl = tk.Button(self.root,text='Save Excel file',
                                 command=self.gui_save_xl)
        self.bsaveas2kml = tk.Button(self.root,text='SaveAs to Kml',
                                   command=self.gui_saveas2kml)
        self.bsave2kml = tk.Button(self.root,text='Update Kml',
                                   command=self.gui_save2kml)
        #self.bsavefig = tk.Button(self.root,text='Save as png',
        #                              command=self.gui_savefig)
        #bmaketext = tk.Button(text='text',command=make_text)
        #bpressed = tk.Button(text='button on',command=make_pressed)
        self.bopenfile.pack()
        self.bsavexl.pack()
        self.bsaveas2kml.pack()
        self.bsave2kml.pack()
        #self.bsavefig.pack()
        tk.Frame(self.root,height=2,width=100,bg='black',relief='sunken').pack(padx=5,pady=5)
        tk.Label(self.root,text='--- Options ---').pack()
        if self.line:
            self.yup = True
            #self.bshowWP = tk.Button(self.root,text='Show Waypoints',
            #                         command=self.bshowpressed)
            self.bplotalt = tk.Button(self.root,text='Plot alt vs time',
                                      command=self.gui_plotalttime)
            self.bplotalt.pack()

        tk.Frame(self.root,height=2,width=100,bg='black',relief='sunken').pack(padx=5,pady=5)    
        tk.Button(self.root,text='Quit',command=self.stopandquit).pack()
        #bpressed.pack()
        #bmaketext.pack()
        self.root.mainloop()

    def gui_addpoint(self):
        'Gui button to add a point via a dialog'
        try:
            from gui import Move_point, ask_option
        except ModuleNotFoundError:
            from .gui import Move_point, ask_option
        try:
            from map_utils import midpoint
        except:
            from .map_utils import midpoint
        r = ask_option(title='Select Option',Text='Select where to put the points',button1='At end',button2='After a\npoint',button3='Between 2\npoints')
        if r.out.get()==0:
            m = Move_point(speed=self.line.ex.speed[-1],pp=self.line.ex.azi[-1])
            self.line.newpoint(m.bear,m.dist)
        elif r.out.get()==1:
            wp_arr = []
            for w in self.line.ex.WP:
                wp_arr.append('WP #%i'%w)
            p0 = Popup_list(wp_arr,title='After which point?',Text='After which point do you want to add ?:',multi=False)
            #print('p0 result ',p0.result[0],p0.result[:],int(p0.result))
            i0 = p0.result
            m = Move_point(speed=self.line.ex.speed[-1],pp=self.line.ex.azi[-1])
            self.line.newpoint(m.bear,m.dist,insert=True,insert_i=i0)        
        else:
            wp_arr = []
            for w in self.line.ex.WP:
                wp_arr.append('WP #%i'%w)
            p = Popup_list(wp_arr,title='Between which points?',Text='Select two points, \nfor adding a central point:',multi=True)
            i_vals = []
            try:
                for pi in p.result:
                    i_vals.append(int(pi)) 
                nul,nul = i_vals[0],i_vals[1]
            except Exception as e:
                import tkinter.messagebox as tkMessageBox
                tkMessageBox.showwarning('Sorry',"Make sure you've selected 2 points: {}".format(e))
            mid_p = midpoint((self.line.ex.lon[i_vals[0]],self.line.ex.lat[i_vals[0]]),(self.line.ex.lon[i_vals[1]],self.line.ex.lat[i_vals[1]]))
            self.line.newpoint(None,None,lat=mid_p[1],lon=mid_p[0],insert=True,insert_i=i_vals[0])     
        self.line.update_labels()
        self.line.draw_canvas()
        

    def gui_movepoints(self):
        'GUI button to move many points at once'
        try:
            from gui import Select_flights,Move_point
        except ModuleNotFoundError:
            from .gui import Select_flights,Move_point
        wp_arr = []
        for w in self.line.ex.WP:
            wp_arr.append('WP #%i'%w)
        try:
            p = Popup_list(wp_arr,title='Move points',Text='Select points to move:',multi=True)
            m = Move_point()
            self.line.moving = True
            for i in p.result:
                self.line.movepoint(i,m.bear,m.dist,last=False)
            self.line.movepoint(0,0,0,last=True)
            self.line.moving = False
        except:
            import tkinter.messagebox as tkMessageBox
            tkMessageBox.showwarning('Sorry','Error occurred unable to move points')
        return
        
    def gui_rotatepoints(self):
        'GUI button to rotate many points at once'
        import tkinter.simpledialog as tkSimpleDialog
        try:
            from gui import Select_flights
        except ModuleNotFoundError:
            from .gui import Select_flights
        wp_arr = []
        for w in self.line.ex.WP:
            wp_arr.append('WP #%i'%w)
        p0 = Popup_list(wp_arr,title='Center rotation point',Text='Select one point to act as center of rotation:',multi=False)
        p = Popup_list(wp_arr,title='Rotate points',Text='Select points to rotate:',multi=True)
        try:
            angle = float(tkSimpleDialog.askstring('Rotation angle','Enter angle of Rotation:'))
        except:
            angle = float(tkSimpleDialog.askstring('Rotation angle','**Invalid number, Please try again**\nEnter angle of Rotation:'))
        if not angle:
            print('Cancelled rotation')
            return
        self.line.moving = True
        # get the rotation point
        lat0,lon0 = self.line.lats[int(p0.result)],self.line.lons[int(p0.result)]
        # rotate agains that center point
        for i in p.result:
        #for i,val in enumerate(p.result):
        #    if val:
            bear,dist = self.line.calc_move_from_rot(i,angle,lat0,lon0)
            self.line.movepoint(i,bear,dist,last=False)
        self.line.movepoint(0,0,0,last=True)
        self.line.moving = False
        
    def gui_fliporder(self):
        'GUI button to flip order of many points at once'
        try:
            from gui import Select_flights
        except ModuleNotFoundError:
            from .gui import Select_flights
        wp_arr = []
        for w in self.line.ex.WP:
            wp_arr.append('WP #%i'%w)
        try:
            p = Popup_list(wp_arr,title='Flip order',Text='Select points to flip their order:',multi=True)
            if p.result is None:
                return
            idx = list(p.result)
            self.line.moving = True
            self.line.fliporder(idx,exclude=['utc','UTC','local','lons','p_info','labels_points'])
            self.line.moving = False
        except Exception as ei:
            import tkinter.messagebox as tkMessageBox
            tkMessageBox.showwarning('Sorry','Error occurred unable to flip order of points')
            print(f'Error flipping points: {ei}',)
        return
        
        
    def gui_addsat(self,label_sep=20):
        'Gui button to add the satellite tracks'
        from tkinter.messagebox import askquestion
        answer = askquestion('Verify import satellite tracks','Do you want to get the satellite tracks from the internet?')
        if answer == 'yes':
            try:
                from map_interactive import load_sat_from_net, get_sat_tracks, plot_sat_tracks
            except ModuleNotFoundError:
                from .map_interactive import load_sat_from_net, get_sat_tracks, plot_sat_tracks
            self.line.tb.set_message('Loading satellite kml File from internet')
            kml = load_sat_from_net()
            if kml:
                self.line.tb.set_message('parsing file...')
                sat = get_sat_tracks(self.line.ex.datestr,kml)
                self.line.tb.set_message('Plotting satellite tracks')
                self.sat_obj = plot_sat_tracks(self.line.m,sat)
        elif answer ==  'no':
            try:
                from map_interactive import load_sat_from_file, get_sat_tracks, plot_sat_tracks
            except ModuleNotFoundError:
                from .map_interactive import load_sat_from_file, get_sat_tracks, plot_sat_tracks
            filename = self.gui_file_select(ext='.kml',ftype=[('All files','*.*'),
                                                         ('Google Earth','*.kml')])
            if not filename:
                print('Cancelled, no file selected')
                return
            self.line.tb.set_message('Opening kml File:'+filename)
            kml = load_sat_from_file(filename)
            self.line.tb.set_message('parsing file...')
            sat = get_sat_tracks(self.line.ex.datestr,kml)
            self.line.tb.set_message('Plotting satellite tracks') 
            if not self.line.large: label_sep = 7
            self.sat_obj = plot_sat_tracks(self.line.m,sat,label_every=label_sep)
        self.line.get_bg()
        
    def dummy_func(self):
        'dummy function that does nothing'
        return

    def gui_annotations(self):
        'Open the Annotations management window for adding/removing special points'
        if not getattr(self.line, 'sp', None):
            print('Special points not initialized')
            return
        Annotations_manager(sp=self.line.sp, line=self.line)

    def gui_addsat_tle(self):
        'Gui button to add the satellite tracks'
        try:
            from map_interactive import get_sat_tracks_from_tle, plot_sat_tracks,get_geostationary_footprint
        except ModuleNotFoundError:
            from .map_interactive import get_sat_tracks_from_tle, plot_sat_tracks,get_geostationary_footprint
        try:
            if self.line.tb.mode == 'zoom rect':
                self.line.tb.zoom()
                print('...stopping zoom and loading satellite tracks')
        except:
            pass
        self.line.tb.set_message('Loading satellite info from sat.tle file')
        sat = get_sat_tracks_from_tle(self.line.ex.datestr)
        self.line.tb.set_message('Loading geostationary satellite footprint from sat.json file')
        geo_sat = get_geostationary_footprint()                
        if geo_sat:
            sat['geos'] = geo_sat
        else:
            print('--- no geostationary satellite footprint was loaded ---')
        self.line.tb.set_message('Plotting Satellite tracks')
        self.sat_obj = plot_sat_tracks(self.line.m,sat,get_bg=self.line.get_bg,tb=self.line.tb)
        self.line.get_bg(redraw=True)
        self.baddsat.config(text='Remove Sat tracks')
        self.baddsat.config(command=self.gui_rmsat,style='Bp.TButton')
        
    def gui_update_tle(self):
        'GUI button function to update sat.tle'
        try:
            from map_interactive import update_sat_tle_file
        except ModuleNotFoundError:
            from .map_interactive import update_sat_tle_file
        
        try:
            self.gui_rmsat()
        except AttributeError:
            pass
        self.line.tb.set_message('Updating satellite info in sat.tle file...')
        update_sat_tle_file()
        
    def gui_openconfig(self):
        'GUI function to open the config folder with system os'
        import os
        import platform
        folder_path = '.'
        system = platform.system()
        if system == "Windows":
            os.startfile(folder_path)
        elif system == "Darwin":
            os.system("open " + folder_path)
        else:  # Assuming Linux or other POSIX systems
            os.system("xdg-open " + folder_path)
        
        
    def gui_rmsat(self):
        'Gui button to remove the satellite tracks'
        self.line.tb.set_message('Removing satellite tracks')
        try:
            self.sat_obj[-1].set_visible(False)
        except:
            pass
        for s in self.sat_obj:
            if type(s) is list:
                for so in s:
                    so.remove()
            else:
                s.remove()
        self.baddsat.config(text='Add Satellite tracks')
        self.baddsat.config(command=self.gui_addsat_tle,style=self.bg)
        self.line.get_bg(redraw=True)
        self.line.tb.set_message('Finished removing satellite tracks')
        
    def gui_addaeronet(self):
        'Gui function to add the aeronet points on the map, with a colorbar'
        try:
            import aeronet
        except ModuleNotFoundError:
            from . import aeronet
        import tkinter.messagebox as tkMessageBox
        from datetime import datetime
        from dateutil.relativedelta import relativedelta
        self.line.tb.set_message('Getting the aeronet files from http://aeronet.gsfc.nasa.gov/')
        latr = [self.line.m.llcrnrlat,self.line.m.urcrnrlat]
        lonr = [self.line.m.llcrnrlon,self.line.m.urcrnrlon]
        aero = aeronet.get_aeronet(daystr=self.line.ex.datestr,lat_range=latr,lon_range=lonr,version='3')
        if not aero:
            self.line.tb.set_message('Failed first attempt at aeronet, trying again')
            aero = aeronet.get_aeronet(daystr=str(datetime.now()-relativedelta(days=1)),lat_range=latr,lon_range=lonr,version='3')
            if not aero:
                tkMessageBox.showwarning('Sorry','Failed to access the aeronet servers or failed to load the files')
                return
        self.line.tb.set_message('Plotting the AOD from aeronet...')
        self.aero_obj = aeronet.plot_aero(self.line.m,aero)
        self.line.get_bg(redraw=True)
        self.baddaeronet.config(text='Remove Aeronet AOD')
        self.baddaeronet.config(command=self.gui_rmaeronet,style='Bp.TButton')
        
    def gui_rmaeronet(self):
        'Gui function to remove the aeronet points on the map'
        self.line.tb.set_message('Removing aeronet AOD values')
        #remove the legend first
        try:
            self.aero_obj[-1].set_visible(False)
        except:
            pass
        try: 
            self.aero_obj.remove()
        except:
            for l in self.aero_obj:
                if type(l) is list:
                    for ll in l:
                        if type(ll) is list:
                            for lll in ll:
                                lll.remove()
                        else:
                            ll.remove()
                else:
                    l.remove()
        self.baddaeronet.config(text='Add current\nAERONET AOD')
        self.baddaeronet.config(command=self.gui_addaeronet,style=self.bg)
        self.line.get_bg(redraw=True)
        self.line.tb.set_message('Finished removing AERONET AOD')
            
        
    def gui_addbocachica(self):
        'GUI handler for adding bocachica foreacast maps to basemap plot'
        import tkinter.messagebox as tkMessageBox
        try:
            filename = self.gui_file_select(ext='.png',ftype=[('All files','*.*'),
                        				  ('PNG','*.png')])
            if not filename:
                print('Cancelled, no file selected')
                return
            print('Opening png File:'+filename)
            img = imread(filename)
        except:
            tkMessageBox.showwarning('Sorry','Loading image file from Bocachica not working...')
            return
        ll_lat,ll_lon,ur_lat,ur_lon = -40.0,-30.0,10.0,40.0
        self.line.addfigure_under(img[42:674,50:1015,:],ll_lat,ll_lon,ur_lat,ur_lon,name=filename)
        #self.line.addfigure_under(img[710:795,35:535,:],ll_lat-7.0,ll_lon,ll_lat-5.0,ur_lon-10.0,outside=True)
        self.baddbocachica.config(text='Remove Forecast\nfrom Bocachica')
        self.baddbocachica.config(command=lambda: self.gui_rmbocachica(filename),style='Bp.TButton')
        
    def gui_rmbocachica(self,name):
        'GUI handler for removing the bocachica forecast image'
        self.line.tb.set_message('Removing bocachica figure under')
        try:
            self.line.m.figure_under[name].remove()
        except:
            for f in self.line.m.figure_under[name]:
                f.remove()
        self.baddbocachica.config(text='Add Forecast\nfrom Bocachica')
        self.baddbocachica.config(command=self.gui_addbocachica,style=self.bg)
        self.line.get_bg(redraw=True)
        
    def gui_addtidbit(self,debug=False):
        'GUI handler for adding tropical tidbit foreacast maps to basemap plot'
        import tkinter.messagebox as tkMessageBox
        import cartopy.crs as ccrs
        try:
            from load_utils import load_from_json
        except ModuleNotFoundError:
            from .load_utils import load_from_json
        import os
        try:
            filename = self.gui_file_select(ext='.png',ftype=[('All files','*.*'),
                        				  ('PNG','*.png')])
            if not filename:
                print('Cancelled, no file selected')
                return
            print('Opening png File:'+filename)
            img = imread(filename)
        except Exception as e:
            tkMessageBox.showwarning('Sorry','Loading image file from Tropical tidbits not working...'+e)
            return
        try:
            regions = load_from_json(os.path.join('.','image_corners_tidbits.json'))
        except IOError:
            try:
                from gui import gui_file_select_fx
            except ModuleNotFoundError:
                from .gui import gui_file_select_fx
            fname = gui_file_select_fx(ext='*.json',ftype=[('All files','*.*'),('JSON corner for regions','*.json')])
            regions = load_from_json(fname)
        except Exception as ei:
            print(' ...using internal corner definitions for Tropical Tidbits')
            print(ei)
            regions = {'CONUS':[18.94,-130.38,57.54,-59.35],
                         'Eastern US':[21.25,-106.64,51.73,-57.46],
                         'North-Central US':[35.61,-105.95,51.94,-76.48],
                         'South-Central US':[24.53,-111.95,43.06,-83.53],
                         'Northeast US':[34.65,-87.84,48.83,-62.72],
                         'Southeast US':[21.51,-99.08,41.20,-67.36],
                         'Northwest US':[37.55,-136.31,56.20,-98.08],
                         'Southwest US':[27.52,-132.12,46.20,-99.32],
                         'Western US':[24.29,-136.69,51.78,-87.48],
                         'North Atlantic':[-1.83,-113.85,69.60,5.10],
                         'Western Atlantic':[3.97,-107.04,42.52,-46.95],
                         'Tropical Atlantic':[3.87,-77.25,42.80,11.68],
                         'Western Pacific':[-1.85,85.88,69.64,-153.85],
                         'Central Pacific':[-1.15,167.75,37.83,-126.64],
                         'Eastern Pacific':[-1.15,-142.25,37.90,-76.64]
                         }
        reg_list = list(regions.keys())
        p0 = Popup_list(reg_list,title='Which Region?',Text='Select the region of the figure:',multi=False)
        source_proj = False
        if reg_list[p0.result] in list(regions.keys()):
            out_reg = regions[reg_list[p0.result]]
            if len(out_reg)<5:
                ll_lat,ll_lon,ur_lat,ur_lon = out_reg 
            else:
                region_data = out_reg
                if isinstance(region_data, dict):
                    # Dictionary format
                    ll_lat,ll_lon,ur_lat,ur_lon = region_data['ll_lat'],region_data['ll_lon'],region_data['ur_lat'],region_data['ur_lon']
                    source_proj = region_data.get('projection', None)
                    coords_are_geographic = region_data.get('coordinates_are_geographic', True)
                    debug = region_data.get('debug',self.debug)
                else:
                    # List format: [ll_lat, ll_lon, ur_lat, ur_lon, proj_info]
                    ll_lat, ll_lon, ur_lat, ur_lon = region_data[:4]
                    source_proj = region_data[4] if len(region_data) > 4 else None
                    coords_are_geographic = region_data[5] if len(region_data) > 5 else True
        transform_crs = ccrs.PlateCarree()
        if source_proj and not coords_are_geographic:
            transform_crs = self._parse_projection(source_proj)
        #ll_lat,ll_lon,ur_lat,ur_lon = regions[reg_list[p0.result]]
        #ll_lat,ll_lon,ur_lat,ur_lon = 21.22,-106.64,51.70,-57.46
        self.line.addfigure_under(img,ll_lat,ll_lon,ur_lat,ur_lon,name=filename,text=filename,transform=transform_crs,debug=debug)
        #self.line.addfigure_under(img[710:795,35:535,:],ll_lat-7.0,ll_lon,ll_lat-5.0,ur_lon-10.0,outside=True)
        self.baddtidbit.config(text='Remove Tropical tidbit')
        self.baddtidbit.config(command=lambda: self.gui_rmtidbit(filename),style='Bp.TButton')
        
    def gui_rmtidbit(self,name):
        'GUI handler for removing the tropical tidbit forecast image'
        self.line.tb.set_message('Removing Tropical tidbit figure under')
        try:
            self.line.m.figure_under[name].remove()
        except:
            for f in self.line.m.figure_under[name]:
                f.remove()
        try:
            self.line.m.figure_under_text[name].remove()
        except:
            try:
                for f in self.line.m.figure_under_text[name]:
                    try:
                        f.remove  
                    except TypeError:
                        pass
            except AttributeError:
                pass
        self.baddtidbit.config(text='Add Tropical tidbit')
        self.baddtidbit.config(command=self.gui_addtidbit,style=self.bg)
        self.line.get_bg(redraw=True)
        
    def gui_addtrajectory(self):
        'GUI handler for adding bocachica foreacast maps to basemap plot'
        import tkinter.messagebox as tkMessageBox
        try:
            filename = self.gui_file_select(ext='.png',ftype=[('All files','*.*'),
                        				  ('PNG','*.png')])
            if not filename:
                print('Cancelled, no file selected')
                return
            print('Opening png File:'+filename)
            img = imread(filename)
        except:
            tkMessageBox.showwarning('Sorry','Loading image file from Bocachica not working...')
            return
        ll_lat,ll_lon,ur_lat,ur_lon = -59.392,-47.46,26.785,47.5
        self.line.addfigure_under(img,ll_lat,ll_lon,ur_lat,ur_lon,name=filename)
        #self.line.addfigure_under(img[710:795,35:535,:],ll_lat-7.0,ll_lon,ll_lat-5.0,ur_lon-10.0,outside=True)
        self.baddtrajectory.config(text='Remove trajectory\nImage')
        self.baddtrajectory.config(command=lambda: self.gui_rmtrajectory(filename),style='Bp.TButton')
        
    def gui_rmtrajectory(self,name):
        'GUI handler for removing the bocachica forecast image'
        self.line.tb.set_message('Removing trajectory figure under')
        try:
            self.line.m.figure_under[name].remove()
        except:
            for f in self.line.m.figure_under[name]:
                f.remove()
        self.baddtrajectory.config(text='Add Trajectory\nImage')
        self.baddtrajectory.config(command=self.gui_addtrajectory,style=self.bg)
        self.line.get_bg(redraw=True)

    def gui_addfigure(self,ll_lat=None,ll_lon=None,ur_lat=None,ur_lon=None,source_proj=None,coords_are_geographic=True,debug=False):
        'GUI handler for adding figures forecast maps to basemap plot'
        import tkinter.simpledialog as tkSimpleDialog
        import tkinter.messagebox as tkMessageBox
        import os
        import numpy as np
        import cartopy.crs as ccrs
        
        try:
            from load_utils import load_from_json
        except ModuleNotFoundError:
            from .load_utils import load_from_json
        try:
            from PIL import Image
            from tkinter.filedialog import askopenfilenames
            from os.path import abspath
            raw_fns = askopenfilenames(defaultextension='.png',
                filetypes=[('All files','*.*'),('PNG','*.png'),('JPEG','*.jpg'),('GIF','*.gif')])
            if not raw_fns:
                print('Cancelled, no file selected')
                return
            filenames = [abspath(f) for f in raw_fns]
        except Exception as ei:
            tkMessageBox.showwarning('Sorry',f'Error occurred during file selection: \n{ei}')
            return
        # load the defined regions    
        try:
            regions = load_from_json(os.path.join('.','image_corners.json'))
        except IOError:
            try:
                from gui import gui_file_select_fx
            except ModuleNotFoundError:
                from .gui import gui_file_select_fx
            fname = gui_file_select_fx(ext='*.json',ftype=[('All files','*.*'),('JSON corner for regions','*.json')])
            regions = load_from_json(fname)
        except Exception as ej:
            tkMessageBox.showwarning('Sorry',f'Error occurred unable to load image_corners json file: \n{ej}')
            return
            
        try:
            reg_list = list(regions.keys())
            reg_list.append('manual')
            p0 = Popup_list(reg_list,title='Which Region?',Text='Select the region of the figure:',multi=False)
            print('... Selected image corners for: {}'.format(reg_list[p0.result]))
            if reg_list[p0.result] in list(regions.keys()):
                out_reg = regions[reg_list[p0.result]]
                if len(out_reg)<5:
                    ll_lat,ll_lon,ur_lat,ur_lon = out_reg 
                else:
                    region_data = out_reg
                    if isinstance(region_data, dict):
                        # Dictionary format
                        ll_lat,ll_lon,ur_lat,ur_lon = region_data['ll_lat'],region_data['ll_lon'],region_data['ur_lat'],region_data['ur_lon']
                        source_proj = region_data.get('projection', None)
                        coords_are_geographic = region_data.get('coordinates_are_geographic', True)
                        debug = region_data.get('debug',debug)
                    else:
                        # List format: [ll_lat, ll_lon, ur_lat, ur_lon, proj_info]
                        ll_lat, ll_lon, ur_lat, ur_lon = region_data[:4]
                        source_proj = region_data[4] if len(region_data) > 4 else None
                        coords_are_geographic = region_data[5] if len(region_data) > 5 else True
        except Exception as ei:
            print(f' ...error with image_corners.json, using the manual image selection: {ei}')
            ll_lat,source_proj = None,None

        if not ll_lat: # manual corner selection
            dialog_result = get_coordinates_and_projection() # The dialog replaces all those individual tkSimpleDialog calls
            if dialog_result:
                coords = dialog_result['coordinates']
                ll_lat,ll_lon,ur_lat,ur_lon = coords['ll_lat'],coords['ll_lon'],coords['ur_lat'],coords['ur_lon'] 
                coords_are_geographic = dialog_result['coordinates_are_geographic']
                projection = dialog_result['projection']
                print(f'...Adding manual image corners: LL({ll_lat},{ll_lon}) UR({ur_lat},{ur_lon}), in geographic: {coords_are_geographic}, with projection: {projection}')
                debug=True
                   
        class _ImageMetaDialog(tkSimpleDialog.Dialog):
            def __init__(self, parent, title, default_label, default_time):
                self._def_label = default_label
                self._def_time = default_time
                self.result = None
                tkSimpleDialog.Dialog.__init__(self, parent, title=title)
            def body(self, master):
                import tkinter as tk
                tk.Label(master, text='Button label:').grid(row=0, column=0, sticky='w', padx=4, pady=3)
                self._lv = tk.StringVar(value=self._def_label)
                lbl_e = tk.Entry(master, textvariable=self._lv, width=30)
                lbl_e.grid(row=0, column=1, padx=4, pady=3)
                tk.Label(master, text='Valid time (DD/MM HH:MM UTC):').grid(row=1, column=0, sticky='w', padx=4, pady=3)
                self._tv = tk.StringVar(value=self._def_time)
                time_e = tk.Entry(master, textvariable=self._tv, width=30)
                time_e.grid(row=1, column=1, padx=4, pady=3)
                return lbl_e
            def apply(self):
                self.result = (self._lv.get().strip(), self._tv.get().strip())

        for filename in filenames:
            try:
                print('Opening png File: %s' % filename)
                img = imread(filename)
                if debug: print('... opened')
            except Exception as ei:
                tkMessageBox.showwarning('Sorry', f'Error loading file: \n{ei}')
                continue
            fpath = os.path.split(filename)
            transform_crs = ccrs.PlateCarree()
            if source_proj and not coords_are_geographic:
                transform_crs = self._parse_projection(source_proj)
            _short, _time_str = self._extract_time_label(fpath[1])
            _def_label = _short or fpath[1][:16].rstrip('._- ')
            dlg = _ImageMetaDialog(self.root, 'Image: {}'.format(fpath[1]), _def_label, _time_str)
            user_label = dlg.result[0] if dlg.result else _def_label
            user_time  = dlg.result[1] if dlg.result else _time_str
            self.line.addfigure_under(img,ll_lat,ll_lon,ur_lat,ur_lon,name=fpath[1],transform=transform_crs,text=fpath[1],debug=debug)
            self._register_figure(fpath[1], ll_lat, ll_lon, ur_lat, ur_lon, transform_crs,
                                  short_override=user_label, time_override=user_time)

    def _extract_time_label(self, name, label=None):
        'Return (short_label, time_str) from a WMS label string or image filename; time_str is DD/MM HH:MM UTC'
        import re
        time_str = ''
        short = ''
        if label:
            m = re.search(r'(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})', label)
            if m:
                yr, mo, dy, hh, mm = m.groups()
                time_str = '{}/{} {}:{} UTC'.format(dy, mo, hh, mm)
            short = re.sub(r'\s*\d{4}-\d{2}-\d{2}.*', '', label).strip()
            if not short:
                short = re.sub(r'\s*\d{4}[-_]\d{2}.*', '', name).strip('._- ')
            short = short[:15].rstrip(' ._-') or name[:12]
            if not time_str:
                time_str = name[:18].rstrip('._- ')
            return short, time_str
        m = re.search(r'(\d{4})[-_](\d{2})[-_](\d{2})[T_-](\d{2})[-_:]?(\d{2})', name)
        if m:
            yr, mo, dy, hh, mm = m.groups()
            time_str = '{}/{} {}:{} UTC'.format(dy, mo, hh, mm)
        else:
            m = re.search(r'(\d{4})[-_]?(\d{2})[-_]?(\d{2})', name)
            if m:
                yr, mo, dy = m.groups()
                time_str = '{}/{}'.format(dy, mo)
        short = re.sub(r'[_\-]?\d{4}.*', '', name).strip('._- ') or name[:12].rstrip('._- ')
        if not time_str:
            time_str = name[:18].rstrip('._- ')
        return short, time_str

    def _register_figure(self, name, ll_lat, ll_lon, ur_lat, ur_lon, transform, label=None, short_override=None, time_override=None):
        'Register a loaded figure in the multi-image switcher and create its chip button'
        import tkinter as tk
        import tkinter.ttk as ttk
        short, time_str = self._extract_time_label(name, label)
        if short_override is not None:
            short = short_override
        if time_override is not None:
            time_str = time_override
        display_label = short or name[:12]
        display_label += f':{time_str}'
        full_label = label or name
        self.figure_registry[name] = dict(label=display_label, full_label=full_label, time_str=time_str,
            ll_lat=ll_lat, ll_lon=ll_lon, ur_lat=ur_lat, ur_lon=ur_lon, transform=transform)
        self.figure_scrub_enabled[name] = True
        if name in self.figure_button_widgets:
            self.figure_button_widgets[name].destroy()
        chip = ttk.Frame(self.figure_buttons_frame)
        lbl_btn = ttk.Button(chip, text=display_label, command=lambda n=name: self._switch_figure(n), style=self.bg)
        lbl_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ToolTip.createToolTip(lbl_btn, full_label)
        tick_btn = ttk.Button(chip, text='☑', width=2,
            command=lambda n=name: self._toggle_scrub_include(n), style=self.bg)
        tick_btn.pack(side=tk.LEFT)
        x_btn = ttk.Button(chip, text='×', width=2, command=lambda n=name: self.gui_rmfigure(n), style=self.bg)
        x_btn.pack(side=tk.LEFT)
        chip._lbl_btn = lbl_btn
        chip._tick_btn = tick_btn
        self.figure_button_widgets[name] = chip
        self._reflow_figure_buttons()
        self.figure_bg_cache.clear()  # visibility configs changed; force fresh capture for all images
        self._switch_figure(name)
        self._update_time_scrub()
        self.baddfigure.config(text='image ({})'.format(len(self.figure_registry)), style='Bp.TButton')

    def _reflow_figure_buttons(self):
        'Re-grid all figure chips in a single-column vertical stack inside figure_buttons_frame'
        self.figure_buttons_frame.columnconfigure(0, weight=1)
        for i, nm in enumerate(self.figure_registry.keys()):
            if nm in self.figure_button_widgets:
                self.figure_button_widgets[nm].grid(in_=self.figure_buttons_frame, row=i, column=0, padx=1, pady=1, sticky='we')

    def _view_key(self):
        'Rounded axis-limit tuple used to validate the per-image bg cache after zoom/pan'
        ax = self.line.line.axes
        xl, xr = ax.get_xlim()
        yl, yr = ax.get_ylim()
        return (round(xl, 3), round(xr, 3), round(yl, 3), round(yr, 3))

    def _switch_figure(self, name):
        'Switch visible background to the named figure; use per-image bg cache to avoid full redraws'
        try: fu = self.line.m.figure_under
        except AttributeError: return
        fut = getattr(self.line.m, 'figure_under_text', {})
        for n, chip in self.figure_button_widgets.items():
            visible = (n == name)
            if n in fu:
                try: fu[n].set_visible(visible)
                except: pass
            if n in fut:
                try: fut[n].set_visible(visible)
                except: pass
            try: chip._lbl_btn.config(style='Bp.TButton' if visible else self.bg)
            except: pass
        try: vk = self._view_key()
        except Exception: vk = None
        cache = self.figure_bg_cache.get(name)
        if cache is not None and vk is not None and cache[1] == vk:
            self.line.bg = cache[0]
            self.line.draw_canvas()
        else:
            self.line.line.figure.canvas.draw()
            self.line.get_bg()
            if vk is not None:
                self.figure_bg_cache[name] = (self.line.bg, vk)

    def _toggle_scrub_include(self, name):
        'Toggle whether this figure is included in the time scrubber'
        self.figure_scrub_enabled[name] = not self.figure_scrub_enabled.get(name, True)
        chip = self.figure_button_widgets.get(name)
        if chip and hasattr(chip, '_tick_btn'):
            chip._tick_btn.config(text='☑' if self.figure_scrub_enabled[name] else '☐')
        self._update_time_scrub()

    def _parse_utc_hours(self, time_str):
        'Parse DD/MM HH:MM UTC string to decimal hours; returns None if not parseable'
        import re
        m = re.search(r'(\d{2})/(\d{2})\s+(\d{2}):(\d{2})', time_str or '')
        if m:
            dy, mo, hh, mm = m.groups()
            return int(hh) + int(mm) / 60.0
        return None

    def _update_time_scrub(self):
        'Gather tick-enabled image times and forward to the toolbar scrubber'
        times = [(self._parse_utc_hours(info.get('time_str', '')), nm)
                 for nm, info in self.figure_registry.items()
                 if self.figure_scrub_enabled.get(nm, True)]
        times = [(h, nm) for h, nm in times if h is not None]
        times.sort()
        try: self.line.tb.set_scrub_times(times)
        except Exception as e: print('Could not update scrub times: {}'.format(e))

    def _parse_projection(self, proj_info):
        """Parse projection information and return cartopy CRS object"""
        import cartopy.crs as ccrs
        import inspect
        import tkinter.messagebox as tkMessageBox
        if isinstance(proj_info, str):
            # Handle string-based projection definitions
            try:
                return ccrs.__dict__[proj_info]()
                
            except:                     
                if proj_info.lower() == 'platecarree' or proj_info.lower() == 'geographic':
                    return ccrs.PlateCarree()
                elif proj_info.lower() == 'mercator':
                    return ccrs.Mercator()
                elif proj_info.lower().startswith('utm'):
                    # Extract zone number from string like 'utm_33n'
                    zone = int(proj_info.split('_')[1][:-1])
                    southern = proj_info.split('_')[1][-1].lower() == 's'
                    return ccrs.UTM(zone=zone, southern_hemisphere=southern)
                elif proj_info.lower() == 'lambert_conformal' or proj_info.lower() == 'lambertconformal':
                    return ccrs.LambertConformal()
                elif proj_info.lower() == 'lambert_azimuthal_equal_area' or proj_info.lower() == 'lambertazimuthalequalarea':
                    return ccrs.LambertAzimuthalEqualArea()
                # Add more projections as needed
                else:
                    tkMessageBox.showwarning('Bad projection name',f'The projection defined as {proj_info} does not match any available ccrs definition.')
            
        elif isinstance(proj_info, dict):
            # Handle dictionary-based projection definitions
            try:
                return_ccrs = ccrs.__dict__[proj_info.get('type', '')]
                sig = inspect.signature (return_ccrs.__init__)
                kwargs = {}
                for param_name,param in sig.parameters.items():
                    if param_name=='self': continue
                    if param.default != sig.empty:
                        kwargs[param_name] = proj_info.get(param_name,param.default)
                    else:
                        kwargs[param_name] = proj_info.get(param_name,-999)
                        if kwargs[param_name] == -999:
                            tkMessageBox.showwarning('Bad projection definition',f'The projection defined as {return_ccrs} is missing the parameter named: {param_name}')
                return return_ccrs(**kwargs)
            except Exception as ei:
                print(f' *** Error getting the projection of the image, error: {ei} ***')
                proj_type = proj_info.get('type', '').lower()
                
                if proj_type == 'platecarree':
                    return ccrs.PlateCarree(
                        central_longitude=proj_info.get('central_longitude', 0))
                elif proj_type == 'stereographic':
                    return ccrs.Stereographic(
                        central_latitude=proj_info.get('central_latitude', 90),
                        central_longitude=proj_info.get('central_longitude', 0))
                elif proj_type == 'lambert_conformal' or proj_type == 'lambertconformal':
                    return ccrs.LambertConformal(
                        central_latitude=proj_info.get('central_latitude', 39),
                        central_longitude=proj_info.get('central_longitude', -96),
                        standard_parallels=proj_info.get('standard_parallels', (33, 45)))
                elif proj_type == 'lambert_azimuthal_equal_area' or proj_type == 'lambertazimuthalequalarea':
                    return ccrs.LambertAzimuthalEqualArea(
                        central_latitude=proj_info.get('central_latitude', 0),
                        central_longitude=proj_info.get('central_longitude', 0),
                        false_easting=proj_info.get('false_easting', 0),
                        false_northing=proj_info.get('false_northing', 0),
                        globe=proj_info.get('globe_radius', None))
                elif proj_type == 'utm':
                    return ccrs.UTM(
                        zone=proj_info.get('zone', 33),
                        southern_hemisphere=proj_info.get('southern_hemisphere', False))
                else:
                    tkMessageBox.showwarning('Bad projection name',f'The projection defined as {proj_type} does not match any available ccrs definition.')
            # Add more dictionary-based projections as needed
    
        return None    
    
    def _transform_corners_from_geographic(self, ll_lat, ll_lon, ur_lat, ur_lon, target_crs):
        """Transform corner coordinates from geographic (lat/lon) to target projection"""
        import cartopy.crs as ccrs
        
        # Transform from geographic coordinates to target projection
        ll_x, ll_y = target_crs.transform_point(ll_lon, ll_lat, ccrs.PlateCarree())
        ur_x, ur_y = target_crs.transform_point(ur_lon, ur_lat, ccrs.PlateCarree())
        
        # Convert back to lat/lon if needed (depending on your addfigure_under implementation)
        if hasattr(target_crs, 'transform_point'):
            # If your system expects lat/lon, transform back to geographic
            ll_lat_new, ll_lon_new = ccrs.PlateCarree().transform_point(ll_x, ll_y, target_crs)
            ur_lat_new, ur_lon_new = ccrs.PlateCarree().transform_point(ur_x, ur_y, target_crs)
            return ll_lat_new, ll_lon_new, ur_lat_new, ur_lon_new
        else:
            # Return projected coordinates directly
            return ll_y, ll_x, ur_y, ur_x  # Note: might need to swap x,y depending on convention


    def _transform_corners_projection_to_projection(self, ll_x, ll_y, ur_x, ur_y, source_crs, target_crs):
        """Transform corner coordinates from source projection units to target projection"""
        import cartopy.crs as ccrs
        
        # Transform from source projection to target projection
        ll_x_new, ll_y_new = target_crs.transform_point(ll_x, ll_y, source_crs)
        ur_x_new, ur_y_new = target_crs.transform_point(ur_x, ur_y, source_crs)
        
        # Convert back to lat/lon if needed (depending on your addfigure_under implementation)
        if hasattr(target_crs, 'transform_point'):
            # If your system expects lat/lon, transform to geographic
            ll_lat_new, ll_lon_new = ccrs.PlateCarree().transform_point(ll_x_new, ll_y_new, target_crs)
            ur_lat_new, ur_lon_new = ccrs.PlateCarree().transform_point(ur_x_new, ur_y_new, target_crs)
            return ll_lat_new, ll_lon_new, ur_lat_new, ur_lon_new
        else:
            # Return projected coordinates directly
            return ll_y_new, ll_x_new, ur_y_new, ur_x_new
    def _detect_coordinate_type(self, ll_val, ll_val2, ur_val, ur_val2, source_crs=None):
        """
        Automatically detect if coordinates are geographic (lat/lon) or projection units
        Returns True if coordinates appear to be geographic, False if projection units
        """
        import cartopy.crs as ccrs
        
        # Check for obvious geographic coordinate ranges
        if (-90 <= ll_val <= 90 and -90 <= ur_val <= 90 and 
            -180 <= ll_val2 <= 180 and -180 <= ur_val2 <= 180):
            # Values are within geographic bounds
            if source_crs and not isinstance(source_crs, ccrs.PlateCarree):
                # If we have a non-geographic projection but values are in geo range,
                # they could be either - use additional heuristics
                
                # Check if the values make sense for the projection
                if isinstance(source_crs, (ccrs.UTM, ccrs.Mercator)):
                    # UTM/Mercator typically have much larger coordinate values
                    if (abs(ll_val) < 100 and abs(ll_val2) < 100 and 
                        abs(ur_val) < 100 and abs(ur_val2) < 100):
                        return True  # Likely geographic
                    else:
                        return False  # Likely projection units
                
                # For other projections, assume geographic if in valid range
                return True
            else:
                # No projection specified or PlateCarree, assume geographic
                return True
        else:
            # Values outside geographic bounds, must be projection units
            return False


    def _transform_corners(self, ll_lat, ll_lon, ur_lat, ur_lon, source_crs, target_crs):
        """Legacy method - kept for backward compatibility"""
        return self._transform_corners_projection_to_projection(ll_lat, ll_lon, ur_lat, ur_lon, source_crs, target_crs)

    
    
    def gui_rmfigure(self,name):
        'GUI handler for removing the forecast image'
        self.line.tb.set_message('Removing figure under')
        try:
            self.line.m.figure_under[name].remove()
        except:
            try:
                for f in self.line.m.figure_under[name]:
                    f.remove()
            except: pass
        try:
            self.line.m.figure_under_text[name].remove()
        except:
            try:
                for f in self.line.m.figure_under_text[name]:
                    try:
                        f.remove
                    except TypeError:
                        pass
            except AttributeError:
                pass
        self.figure_registry.pop(name, None)
        self.figure_scrub_enabled.pop(name, None)
        self.figure_bg_cache.pop(name, None)
        chip = self.figure_button_widgets.pop(name, None)
        if chip: chip.destroy()
        self._reflow_figure_buttons()
        self._update_time_scrub()
        remaining = list(self.figure_registry.keys())
        if remaining:
            self._switch_figure(remaining[-1])
            self.baddfigure.config(text='image ({})'.format(len(remaining)), style='Bp.TButton')
        else:
            self.baddfigure.config(text='image', command=self.gui_addfigure, style=self.bg)
        n_mss = sum(1 for k in self.figure_registry if k.startswith('MSS_'))
        if n_mss == 0:
            try: self.baddmss.config(text='MSS models', command=self.gui_add_MSS, style=self.bg)
            except: pass
        self.line.get_bg(redraw=True)
        
    def gui_addgeos(self):
        'wrapper for the add wms function, specifically for GEOS'
        img,label,img_leg = self.add_WMS(website='http://wms.gsfc.nasa.gov/cgi-bin/wms.cgi?project=GEOS.fp.fcst.inst1_2d_hwl_Nx')
        if img:
            r = self.add_wms_images(img,img_leg,name='GEOS',text=label)
            if r:
                self.baddgeos.config(text='Remove GEOS Forecast')
                self.baddgeos.config(command=self.gui_rmgeos,style='Bp.TButton')
            
    def gui_add_any_WMS(self,filename='WMS.txt'):
        'Button to add any WMS layer defined in a WMS txt file, each line has name of server, then the website'
        try:
            from map_interactive import load_WMS_file
        except ModuleNotFoundError:
            from .map_interactive import load_WMS_file
        out = load_WMS_file(filename)
        arr = ['{} : {}'.format(dict['name'],dict['website']) for dict in out]
        popup = Popup_list(arr,title='Select WMS server to load graphics capabilities')
        i = popup.var.get()
        self.line.tb.set_message('Selected WMS server: {}'.format(out[i]['name']))
        img,label,img_leg = self.add_WMS(website=out[i]['website'],printurl=True,notime=out[i]['notime'])
        if img:
            if 'epsg3413' in out[i]['website']:
                import cartopy.crs as ccrs
                tr = ccrs.epsg(3413)
            else:
                tr = None
            r = self.add_wms_images(img,img_leg,name='WMS',text=label,transform=tr)
            if r:
                self.wmsname = out[i]['name']
                self.baddwms.config(text='Remove WMS: {}'.format(out[i]['name']))
                self.baddwms.config(command=lambda: self.gui_rm_wms('WMS'),style='Bp.TButton')
                
    def gui_add_MSS(self,filename='MSS.txt'):
        'Button to add MSS model layers defined in a MSS txt file, each line has name of server, then the website, nearly same as WMS, but with mss projections'
        try:
            from map_interactive import load_WMS_file
        except ModuleNotFoundError:
            from .map_interactive import load_WMS_file
        out = load_WMS_file(filename)
        if len(out)>1:
            arr = ['{} : {}'.format(dict['name'],dict['website']) for dict in out]
            popup = Popup_list(arr,title='Select MSS server to load graphics capabilities')
            i = popup.var.get()
            if popup.result is None:
                self.line.tb.set_message('MSS Cancelled')
                return                
        else:
            i=0
        self.line.tb.set_message('Selected MSS server: {}'.format(out[i]['name']))
        bbo0 = self.line.m.convert_latlon(self.line.m.llcrnrlon,self.line.m.llcrnrlat)
        bbo1 = self.line.m.convert_latlon(self.line.m.urcrnrlon,self.line.m.urcrnrlat)      
        bbox = (bbo0[0],bbo0[1],bbo1[0],bbo1[1])
        img,label,img_leg = self.add_WMS(website=out[i]['website'],printurl=True,notime=out[i]['notime'],mss_crs=True,bbox=bbox,multi_time=True)
        batch = getattr(self, '_mss_batch_results', None) or ([(img,label,img_leg)] if img else [])
        self._mss_batch_results = []
        if batch:
            transform = self.line.m.proj
            ll_lat, ur_lat = self.line.m.llcrnrlat, self.line.m.urcrnrlat
            ll_lon, ur_lon = self.line.m.llcrnrlon, self.line.m.urcrnrlon
            for img_r, label_r, img_leg_r in batch:
                _, mss_time = self._extract_time_label('', label_r)
                mss_name = 'MSS_{}'.format(mss_time.replace('/', '').replace(':', '').replace(' ', '_'))
                r = self.add_wms_images(img_r,img_leg_r,name=mss_name,text=label_r,transform=transform)
                if r:
                    self.wmsname = out[i]['name']
                    self._register_figure(mss_name, ll_lat, ll_lon, ur_lat, ur_lon, transform, label=label_r)
            n_mss = sum(1 for k in self.figure_registry if k.startswith('MSS_'))
            self.baddmss.config(text='MSS ({})'.format(n_mss), command=self.gui_add_MSS, style='Bp.TButton')
            
    def _add_SUA_via_WFS(self, cql_active, cql_24h, cql_undefined, now_str):
        'Fetch SUA GeoJSON via WFS and plot as vector patches; returns True on success'
        import urllib.request, urllib.parse, json, cartopy.crs as ccrs
        try:
            from shapely.geometry import shape
        except ImportError:
            print('shapely not available — cannot use WFS path'); return False

        wfs_base = ('https://sua.faa.gov/geoserver/wfs?SERVICE=WFS&version=1.1.0'
                    '&request=GetFeature&typename=SUA%3Aschedule'
                    '&outputformat=application%2Fjson&CQL_FILTER=')

        _headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        def close_rings(gdict):
            'Force-close polygon rings — GeoJSON allows implied closure but GEOS requires it'
            t = gdict.get('type', '')
            c = gdict.get('coordinates')
            if not c: return gdict
            if t == 'Polygon':
                gdict = dict(gdict, coordinates=[[r+[r[0]] if r[0]!=r[-1] else r for r in c]])
            elif t == 'MultiPolygon':
                gdict = dict(gdict, coordinates=[[[r+[r[0]] if r[0]!=r[-1] else r for r in poly]
                                                  for poly in mp] for mp in c])
            return gdict
        def fetch_geoms(cql):
            url = wfs_base + urllib.parse.quote(cql)
            print(f'SUA WFS: {url}')
            req = urllib.request.Request(url, headers=_headers)
            with urllib.request.urlopen(req, timeout=60) as r:
                fc = json.loads(r.read())
            geoms = []
            for f in fc['features']:
                if not f.get('geometry'): continue
                #filtering out training routes
                if f.get('properties'): 
                    airtype = str(f['properties'].get('airspace_type',"")).strip().upper()
                    if airtype[0] in {"I", "V","S"}: continue
                try:
                    geoms.append(shape(close_rings(f['geometry'])))
                except Exception as eg:
                    print(f'SUA WFS skipping malformed feature {f.get("id","?")}: {eg}')
            return geoms

        pb = ProgressWindow(self.root, total_steps=7, title='Loading SUA (WFS)')
        try:
            pb.step('Fetching scheduled zones')
            geoms_green  = fetch_geoms(cql_24h)
            pb.step('Fetching active zones')
            geoms_active = fetch_geoms(cql_active)
            pb.step('Fetching undefined zones')
            geoms_undef = fetch_geoms(cql_undefined)
        except Exception as e:
            pb._close_window()
            print(f'SUA WFS fetch failed: {e}'); return False

        try:
            from pyproj import Transformer
            from shapely.geometry import box as shapely_box
            pb.step('Clipping to map extent')
            # get_extent(PlateCarree) always returns degrees regardless of map projection
            ax = self.line.m.ax
            ll_lon, ur_lon, ll_lat, ur_lat = ax.get_extent(ccrs.PlateCarree())
            _tr = Transformer.from_crs(4326, 3857, always_xy=True)
            x0, y0 = _tr.transform(ll_lon, ll_lat)
            x1, y1 = _tr.transform(ur_lon, ur_lat)
            buf = max(abs(x1-x0), abs(y1-y0)) * 0.05
            viewport = shapely_box(min(x0,x1)-buf, min(y0,y1)-buf,
                                   max(x0,x1)+buf, max(y0,y1)+buf)
            def clip_geoms(geom_list):
                out = []
                for g in geom_list:
                    try:
                        if not g.is_valid: g = g.buffer(0)
                        if not g.intersects(viewport): continue
                        clipped = g.intersection(viewport)
                        if not clipped.is_empty: out.append(clipped)
                    except Exception as ec:
                        print(f'SUA WFS skipping unclippable geometry: {ec}')
                return out
            geoms_green  = clip_geoms(geoms_green)
            geoms_active = clip_geoms(geoms_active)
            geoms_undef = clip_geoms(geoms_undef)
            print(f'SUA WFS: {len(geoms_green)} scheduled, {len(geoms_undef)} undefined, {len(geoms_active)} active after clipping')

            
            try:
                self.line.m.figure_under
            except AttributeError:
                self.line.m.figure_under = {}
            try:
                self.line.m.figure_under_text
            except AttributeError:
                self.line.m.figure_under_text = {}

            webmerc = ccrs.epsg(3857)
            def safe_add(geom_list, **kwargs):
                'Try batch add_geometries; fall back one-by-one to skip any GEOS-invalid geometry'
                if not geom_list: return None
                try:
                    return ax.add_geometries(geom_list, webmerc, **kwargs)
                except Exception:
                    result = None
                    for g in geom_list:
                        try:
                            result = ax.add_geometries([g], webmerc, **kwargs)
                        except Exception as eg:
                            print(f'SUA WFS: skipping one geometry during plot: {eg}')
                    return result
            pb.step('Plotting scheduled zones')
            self.line.m.figure_under['SUA'] = safe_add(
                geoms_green, facecolor=(0, 0.53, 0), edgecolor=(0, 0.35, 0),
                alpha=0.1, linewidth=0.8, zorder=3)
            pb.step('Plotting active zones')
            self.line.m.figure_under['SUAactive'] = safe_add(
                geoms_active, facecolor=(1.0, 0.498, 0.314), edgecolor=(0.50, 0, 0),
                alpha=0.3, linewidth=0.8, zorder=4)
            pb.step('Plotting undefined zones')
            self.line.m.figure_under['SUAundef'] = safe_add(
                geoms_undef, facecolor=(0.5, 0.5, 0), edgecolor=(0.70, 0.70, 0.0),
                alpha=0.08, linewidth=1.0, zorder=2)

            label = f'FAA SUA (WFS): active=dark-red, within 120h=green, or undefined=yellow\n{now_str}'
            self.line.m.figure_under_text['SUA'] = self.line.m.ax.text(
                0.0, -0.1, label, transform=self.line.m.ax.transAxes,
                clip_on=False, color='grey')
            pb._show_completion_animation(text='SUA loaded.')
            self.line.get_bg(redraw=True)
            pb.close_immediately()
            return True
        except Exception as e:
            pb._close_window()
            import traceback
            traceback.print_exc()
            print(f'SUA WFS plot failed: {e}'); return False

    def gui_add_SUA_WMS(self):
        'Button to add Special Use Airspace — WFS vector (default) or WMS raster fallback'
        from datetime import datetime, timedelta, timezone
        now_utc = datetime.now(timezone.utc)
        now_str       = now_utc.strftime('%Y-%m-%dT%H:%M:%SZ')
        future_str    = (now_utc + timedelta(hours=120)).strftime('%Y-%m-%dT%H:%M:%SZ')
        future24h_str = (now_utc + timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M:%SZ')
        cql_undef = f"start_time IS NULL" # AND type NOT IN ('I', 'V')"
        cql_24h   = f"(start_time >= '{now_str}' AND end_time < '{future_str}')"
        cql_active = f"start_time <= '{now_str}' AND end_time >= '{now_str}'"

        success = False
        if not getattr(self, 'sua_use_wms', False):
            success = self._add_SUA_via_WFS(cql_active, cql_24h, cql_undef, now_str)
            if not success:
                print('SUA WFS failed — falling back to WMS raster')

        if not success:
            from PIL import Image
            import numpy as np, cartopy.crs as ccrs
            bbo0 = self.line.m.convert_latlon(self.line.m.llcrnrlon, self.line.m.llcrnrlat)
            bbo1 = self.line.m.convert_latlon(self.line.m.urcrnrlon, self.line.m.urcrnrlat)
            bbox = (bbo0[0],bbo0[1],bbo1[0],bbo1[1])
            res = (4420,3260) if (bbox[2]-bbox[0])>60 else None
            wms_args = dict(website='https://sua.faa.gov/geoserver/wms',printurl=True,
                            notime=True,popup=False,hires=True,
                            select_cont_str='schedule',bbox=bbox,res=res)
            print(f'SUA WMS bbox: {bbox}')
            img_green,_,_ = self.add_WMS(select_style_str='green',  CQL_FILTER=cql_24h,   **wms_args)
            if not img_green: return
            img_active,_,_ = self.add_WMS(select_style_str='active', CQL_FILTER=cql_active, **wms_args)
            if not img_active: return
            img_undef,_,_ = self.add_WMS(select_style_str='active',  CQL_FILTER=cql_undef,   **wms_args)
            

            progressbar = ProgressWindow(self.root,total_steps=5,title='Loading SUA images')
            arr_g = np.array(img_green).copy()
            zm_g = arr_g[:,:,3] > 0
            arr_g[zm_g,0]=0; arr_g[zm_g,1]=160; arr_g[zm_g,2]=0
            img_green2 = Image.fromarray(arr_g,'RGBA')
            progressbar.step('Making image green')
            arr_a = np.array(img_active).copy()
            zm_a = arr_a[:,:,3] > 0
            arr_a[zm_a,0]=180; arr_a[zm_a,1]=0; arr_a[zm_a,2]=0
            img_active2 = Image.fromarray(arr_a,'RGBA')
            label = f'FAA SUA: active=dark-red, within 120h or undefined=green\n{now_str}'
            r = self.add_wms_images(img_green2,False,name='SUA',text=label,alpha=1.0,
                                    ylim=[bbox[1],bbox[3]],xlim=[bbox[0],bbox[2]],
                                    transform=ccrs.PlateCarree())
            progressbar.step('add green image')
            self.line.get_bg(redraw=True)
            progressbar.step('redraw')
            r = self.add_wms_images(img_active2,False,name='SUAactive',text=None,alpha=0.5,
                                    ylim=[bbox[1],bbox[3]],xlim=[bbox[0],bbox[2]],
                                    transform=ccrs.PlateCarree())
            progressbar.step('add active image')
            progressbar._show_completion_animation(text='Done.')
            progressbar._close_window()
            success = r

        if success:
            self.baddsua.config(text='Remove SUA')
            self.baddsua.config(command=self.gui_rm_SUA_WMS,style='Bp.TButton')

    def gui_add_CAN_Air(self):
        'Button to add the Canadian restricted airspaces'
        import tkinter.messagebox as tkMessageBox
        try:
            from plot_canadian_airspace import plot_filled_kml
        except ModuleNotFoundError:
            from .plot_canadian_airspace import plot_filled_kml
            
        kmz_file = './Canadian_classF_Airspaces.kmz'
        try:
            self.line.tb.set_message('Reading the Canadian Airspace Class F KMZ')
            self.can_air = plot_filled_kml(kmz_file,self.line.m,addlabels=False,color='coral')
        except Exception as ei:
            print(' *** Issue adding the kmz file: {} - {}'.format(kmz_file,ei))
            self.line.tb.set_message('Problem with kmz file:{}'.format(kmz_file))
            tkMessageBox.showwarning('Problem adding kmz',f'Issue adding the kml file: {kmz_file} - {ei}') 
            self.can_air = None
        
        if self.can_air:
            self.baddcanair.config(text='Remove Canadian Airspace')
            self.baddcanair.config(command=self.gui_rm_CAN_Air,style='Bp.TButton')
            self.line.get_bg(redraw=True)
            
        
    def gui_add_kml(self):
        'Button function to add any kml/kmz file'
        r = self.add_kml()
        
        if r:
            self.baddkml.config(text='Remove KML/KMZ')
            self.baddkml.config(command=self.gui_rm_kml,style='Bp.TButton')
            
    def gui_add_FIR(self):
        'Button function to add FIR boundaries from kmz file'
        import os
        r = self.add_kml(fname=os.path.join('.','firs.kmz'),name='FIR')
        
        if r:
            self.baddfir.config(text='Remove FIR boundaries')
            self.baddfir.config(command=self.gui_rm_fir,style='Bp.TButton')
            self.line.get_bg(redraw=True)
            
    def gui_addcoast(self):
        'Making a noundary of the coast on the map'
        from shapely.ops import unary_union, transform
        import pyproj
        import cartopy.crs as ccrs
        
        #get the amount buffer to include
        dist_km, dist_nm, unit = ask_coast_buffer_distance()

        if dist_km is None:
            print("User cancelled.")
            return
        NMI = 1852.0               # metres per nautical mile
        buffer_m = dist_nm * NMI
        
        if not self.line.m.land_50m:
            print('problem with coast line')
            return
        coast_geoms = [g for g in self.line.m.land_50m.geometries()]
        coastline = unary_union(coast_geoms)  # one merged geometry
        
        proj_inm = ccrs.LambertConformal(central_longitude=-75,central_latitude=40,standard_parallels=(33, 45))
        to_proj = pyproj.Transformer.from_proj(self.line.m.merc, proj_inm, always_xy=True).transform
        to_pc   = pyproj.Transformer.from_proj(proj_inm,self.line.m.merc,  always_xy=True).transform
        coast_proj = transform(to_proj, coastline)
        territorial_proj = coast_proj.buffer(buffer_m)   # buffer in metres
        territorial_pc = transform(to_pc, territorial_proj)

        self.coast = self.line.m.ax.add_geometries([territorial_pc],crs=self.line.m.merc, facecolor='None', edgecolor='lightblue', linewidth=1.0,alpha=1.0, zorder=2)
            
        self.baddcoast.config(text='Remove Coast Buffer')
        self.baddcoast.config(command=self.gui_rm_coast,style='Bp.TButton')
        self.line.get_bg(redraw=True)
        
    def gui_rm_coast(self):
        'Remove the coast buffer'
        self.line.tb.set_message('Removing Coastal Buffer')
        try:
            self.coast[-1].set_visible(False)
        except:
            try:
                self.coast.set_visible(False)
            except:
                pass
        if type(self.coast) is list:            
            for s in self.coast:
                if type(s) is list:
                    for so in s:
                        so.remove()
                else:
                    s.remove()
        else:
            self.coast.remove()
        self.baddcoast.config(text='Coast buffer')
        self.baddcoast.config(command=self.gui_addcoast,style=self.bg)
        self.line.get_bg(redraw=True)

    def gui_toggle_nightshade(self):
        'Toggle day/night shading visibility; button label and style reflect current state'
        tb = getattr(self.line, 'tb', None)
        if tb is None:
            return
        artist = getattr(tb, 'nightshade_artist', None)
        if artist is None:
            # Nightshade not yet drawn — enable and draw it at the current scrub time
            tb._nightshade_enabled = True
            try:
                t = float(tb._scrub_var.get())
            except Exception:
                t = float(self.line.ex.utc[0])
            tb._update_nightshade(t)
            self.btoggle_nightshade.config(text='Remove day/night', style=self.bg)
        else:
            # Toggle visibility
            try:
                artist.set_visible(not artist.get_visible())
            except Exception:
                pass
            visible = False
            try:
                visible = artist.get_visible()
            except Exception:
                pass
            tb._nightshade_enabled = visible
            if visible:
                self.btoggle_nightshade.config(text='Remove day/night', style=self.bg)
            else:
                self.btoggle_nightshade.config(text='Add day/night', style='Bp.TButton')
        self.line.get_bg(redraw=True)

    def gui_add_NATS(self,color='tan'):
        'Button function to add NATS tracks'
        try:
            from flightnav_utils import get_NATs
        except ModuleNotFoundError:
            from .flightnav_utils import get_NATs 
        try:
            from map_interactive import plot_tracks
        except ModuleNotFoundError:
            from .map_interactive import plot_tracks
        self.line.tb.set_message('Adding North-Atlantic tracks')    
        tracks = get_NATs()
        self.nats = plot_tracks(tracks,self.line.m,color=color)
        
        if tracks:
            self.baddnats.config(text='Remove NAT routes')
            self.baddnats.config(command=self.gui_rm_nat,style='Bp.TButton')
            self.line.get_bg(redraw=True)
            
    def gui_add_POCATS(self,color='tan'):
        'Button function to add POCATS tracks'
        try:
            from flightnav_utils import get_POCATS
        except ModuleNotFoundError:
            from .flightnav_utils import get_POCATS
        try:
            from map_interactive import plot_tracks
        except ModuleNotFoundError:
            from .map_interactive import plot_tracks
        self.line.tb.set_message('Adding Pacific-Oceanic tracks')
        tracks = get_POCATS()
        self.pocats = plot_tracks(tracks,self.line.m,color=color)    
       
        if tracks:
            self.baddpocats.config(text='Remove PACOTS routes')
            self.baddpocats.config(command=self.gui_rm_pocat,style='Bp.TButton')
            self.line.get_bg(redraw=True)
            
    def gui_rm_nat(self):        
        'removing the NATS tracks'
        
        try:
            nul = [n.set_visible(False) for n in self.nats]
        except:
            pass
        for s in self.nats:
            if type(s) is list:
                for so in s:
                    so.remove()
            else:
                s.remove()
        
        self.baddnats.config(text='North Atlantic routes')
        self.baddnats.config(command=self.gui_add_NATS,style=self.bg)
        self.line.get_bg(redraw=True)
        
    def gui_rm_pocat(self):        
        'removing the POCATS tracks'
        
        try:
            nul = [n.set_visible(False) for n in self.pocats]
        except:
            pass
        for s in self.pocats:
            if type(s) is list:
                for so in s:
                    so.remove()
            else:
                s.remove()
        
        self.baddpocats.config(text='Pacific-Oceanic routes')
        self.baddpocats.config(command=self.gui_add_POCATS,style=self.bg)
        self.line.get_bg(redraw=True)
        
    def gui_rm_CAN_Air(self):        
        'removing the Canadian Airspace'
        
        try:
            nul = [n.set_visible(False) for n in self.can_air]
        except:
            pass
        for s in self.can_air:
            if type(s) is list:
                for so in s:
                    so.remove()
            else:
                s.remove()
        
        self.baddcanair.config(text='Restricted Airspace\n[CAN]')
        self.baddcanair.config(command=self.gui_add_CAN_Air,style=self.bg)
        self.line.get_bg(redraw=True)
            
    def gui_rm_fir(self):
        'Gui button to remove the satellite tracks'
        self.line.tb.set_message('Removing FIR')
        try:
            self.FIR[-1].set_visible(False)
        except:
            pass
        for s in self.FIR:
            if type(s) is list:
                for so in s:
                    so.remove()
            else:
                s.remove()
        self.baddfir.config(text='FIR boundaries')
        self.baddfir.config(command=self.gui_add_FIR,style=self.bg)
        self.line.get_bg(redraw=True)
            
    def add_kml(self,fname=None,color='tab:pink',name='kmls'):
        'function to add kml'
        import tkinter.messagebox as tkMessageBox
        try:
            from map_interactive import plot_kml
        except ModuleNotFoundError:
            from .map_interactive import plot_kml
        if not fname:
            fname = self.gui_file_select(ext='.kml',ftype=[('All files','*.*'),
                                                          ('KML','*.kml'),('KMZ','*.kmz')])
        try:
            self.line.tb.set_message('Adding kml file:{}'.format(fname))
            self.__dict__[name] = plot_kml(fname,self.line.m,color=color)
            return True
        except Exception as ei:
            print(' *** Issue adding the kml file: {} - {}'.format(fname,ei))
            self.line.tb.set_message('Problem with kml file:{}'.format(fname))
            tkMessageBox.showwarning('Problem adding kml',f'Issue adding the kml file: {fname} - {ei}')
            return False
           
    def gui_rm_kml(self,name='kmls'):
        'Gui button to remove the satellite tracks'
        self.line.tb.set_message('Removing KML/KMZ')
        try:
            self.kmls[-1].set_visible(False)
        except:
            pass
        for s in self.kmls:
            if type(s) is list:
                for so in s:
                    so.remove()
            else:
                s.remove()
        self.baddkml.config(text='KML/KMZ')
        self.baddkml.config(command=self.gui_add_kml,style=self.bg)
        self.line.get_bg(redraw=True)
            
    def add_WMS(self,website='http://wms.gsfc.nasa.gov/cgi-bin/wms.cgi?project=GEOS.fp.fcst.inst1_2d_hwl_Nx',
                printurl=False,notime=False,popup=False,cql_filter=None,hires=False,res=(1080,720),
                vert_crs=False,mss_crs=False,xlim=None,ylim=None,bbox=None,select_cont_str=None,select_style_str=None,multi_time=False,**kwargs): #GEOS.fp.fcst.inst1_2d_hwl_Nx'):

        'GUI handler for adding the figures from WMS support of GEOS'
        try:
            from gui import Popup_list,inittime_sel_fx
            from map_interactive import convert_ccrs_to_epsg, get_center_lonlat
        except ModuleNotFoundError:
            from .gui import Popup_list,inittime_sel_fx
            from .map_interactive import convert_ccrs_to_epsg, get_center_lonlat
        
        import tkinter.messagebox as tkMessageBox
        import cartopy.crs as ccrs
        from datetime import datetime, timedelta
        if self.debug:
            self.setup_logging()
        
        if hires:
            res = (6220,4060) if (bbox[2]-bbox[0])>100 else (2160,1680)
        #self.line.m.usestereformss = False
        if popup:
            tkMessageBox.showwarning('Downloading from internet','Trying to load data from {}\n with most current model/measurements'.format(website.split('/')[2]))
        self.root.config(cursor='exchange')
        self.root.update()
        
        use_init_time_fx = any([mss_crs,vert_crs]) #use init time function if using the MSS
        
        # Get capabilities
        try: 
            from owslib.wms import WebMapService
            from owslib.util import openURL
            from io import StringIO,BytesIO
            from PIL import Image
            print('Loading WMS from :'+website.split('/')[2])
            self.line.tb.set_message('Loading WMS from :'+website.split('/')[2])
            custom_headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            #WebMapService.getmap = clean_wms_args(WebMapService.getmap)
            wms = WebMapService(website, headers=custom_headers)
            wms.getmap = clean_wms_args(wms.getmap)
            cont = list(wms.contents)
        except Exception as ie:
            print(ie)
            self.root.config(cursor='')
            tkMessageBox.showwarning('Sorry','Loading WMS map file from '+website.split('/')[2]+' servers not working...')
            return False, None, False
        titles = [wms[c].title for c in cont]
        arr = [x.split('-')[-1]+':  '+y for x,y in zip(cont,titles)]
        arrs = arr
        if mss_crs:
            #take out the vertical and line plots from MSS
            i_maps = [i for i,m in enumerate(cont) if ('.VS' not in m) and ('.LS' not in m)]
            arrs = [arr[i] for i in i_maps]
        elif vert_crs:
            i_maps = [i for i,m in enumerate(cont) if '.VS' in m]
            arrs = [arr[i] for i in i_maps]
        target_idx = None
        if select_cont_str:
            target_string = select_cont_str.lower()
            target_idx = next((i for i, k in enumerate(cont) if target_string in str(wms.contents[k].title).lower() or target_string in str(k).lower()), None)
        if target_idx is None:
            self.root.config(cursor='')
            popup = Popup_list(arrs)
            ii = popup.var.get()
            if popup.result is None:
                print('WMS map selection cancelled')
                return False, None, False
        else:
            ii = target_idx
        if any([mss_crs,vert_crs]): 
            i = i_maps[ii]
        else:
            i = ii
        wms_layer_title = titles[i].split(',')[-1]
        self.line.tb.set_message('Selected WMS map: '+wms_layer_title)
        print('Selected WMS map: '+wms_layer_title)
        
        self.root.config(cursor='exchange')
        self.root.update()
        
        self._mss_batch_results = []
        _pending_times = []
        if wms[cont[i]].timepositions:
            times = wms[cont[i]].timepositions
            if mss_crs and multi_time:
                jpop = Popup_list(times,title='Select Valid Times',multi=True)
            else:
                jpop = Popup_list(times,title='Select Valid Times')
            if jpop.result is None:
                print('Valid Times selection cancelled')
                return False, None, False
            if mss_crs and multi_time and jpop.multi:
                sel_idxs = list(jpop.result)
                if not sel_idxs:
                    print('Valid Times selection cancelled')
                    return False, None, False
                time_sel = times[sel_idxs[0]].strip()
                _pending_times = [times[j].strip() for j in sel_idxs[1:]]
            else:
                time_sel = times[jpop.var.get()].strip()
            if '/' in time_sel:
                tss = time_sel.split('/')
                time_sel = tss[1]
                try:
                    import dateutil.parser
                    begin_time = dateutil.parser.parse(tss[0])
                    end_time = dateutil.parser.parse(tss[1])
                    plan_time = dateutil.parser.parse(self.line.ex.datestr)
                    if (plan_time>begin_time) & (plan_time<end_time):
                        time_sel = self.line.ex.datestr+'T12:00:00Z'
                    elif plan_time>end_time:
                        time_sel = tss[1]
                    elif plan_time<begin_time:
                        time_sel = tss[0]
                    print('Selected time span:{}'.format(time_sel))
                except:
                    pass
        else:
            time_sel = None
        if not time_sel:
            time_sel = datetime.now().strftime('%Y-%m-%d')+'T12:00'
            if 'gibs.earthdata' in website:
                time_sel = datetime.now().strftime('%Y-%m-%d')
        if notime:
            time_sel = None
                       
        if wms[cont[i]].elevations:
            elevations = wms[cont[i]].elevations
            jpop = Popup_list(elevations,title='Select Valid Elevations')
            if jpop.result is None:
                print('Valid Elevations selection cancelled')
                return False, None, False
            elev_sel = elevations[jpop.var.get()]
            kwargs['elevation'] = elev_sel
        else:
            elev_sel = None
            
        if wms[cont[i]].crsOptions:
            #print('building the ccrs')
            ccrs_val = convert_ccrs_to_epsg(self.line.m.proj_name)
            ccrs_str = '{}'.format(ccrs_val)
            crss = wms[cont[i]].crsOptions
            if vert_crs: ccrs_str = 'VERT'
            srss = [c for c in crss if c.find(ccrs_str)>-1]
            if mss_crs: 
                if 'stere' in self.line.m.proj_name.lower():
                    srss = ['mss:stere,{0},{1},{1}'.format(*get_center_lonlat(self.line.m.proj))]
                if 'lambertazi' in self.line.m.proj_name.lower():
                    lon0,lat0 = get_center_lonlat(self.line.m.proj)
                    #self.line.m.usestereformss = ccrs.NorthPolarStereo(central_longitude=lon0,true_scale_latitude=lat0)
                    srss = ['mss:laea,{0},{1}'.format(*get_center_lonlat(self.line.m.proj))]
            if len(srss)>0:
                srs = srss[0]
            else:
                kpop = Popup_list(crss,title='No matching EPSG values, please select')
                if kpop.result is None:
                    print('EPSG values selection cancelled')
                    return False, None, False
                srs = crss[kpop.var.get()]
                bbox_in = bbox
                try:
                    ccrs_val = int(srs.split(':')[1])
                    tr_init = ccrs.epsg(ccrs_val)
                    xlim_tr,ylim_tr = tr_init.transform_points([self.line.m.llcrnrlon,self.line.m.urcrnrlon],[self.line.m.llcrnrlat,self.line.m.urcrnrlat],self.line.m.proj,)
                    bbox = (xlim_tr[0],ylim_tr[0],xlim_tr[1],ylim_tr[1])
                except:
                    bbox = bbox_in
                    pass
        else:
            srs = 'epsg:4326'
            
        if wms[cont[i]].styles:
            style = [k+':'+wms[cont[i]].styles[k]['title'] for k in wms[cont[i]].styles]
            style_list = [k for k in wms[cont[i]].styles]
            target_style_idx = None
            if select_style_str:
                target_style_idx = next((j for j,k in enumerate(style_list) if select_style_str.lower() in k.lower()),None)
            if target_style_idx is not None:
                style_sel = style_list[target_style_idx]
            elif select_style_str:
                # requested style not found in capabilities — use first available, no popup
                style_sel = style_list[0]
                print(f'WMS style "{select_style_str}" not found, using "{style_sel}". Available: {style_list}')
            elif len(style_list)<2:
                style_sel = style_list[0]
            else:
                jpop = Popup_list(style,title='Select Style')
                if jpop.result is None:
                    print('Style selection cancelled')
                    return False, None, False
                style_sel = style_list[jpop.var.get()].strip()
            kwargs['styles'] = [style_sel]
        try:
            if use_init_time_fx:
                inittime_sel = inittime_sel_fx(wms.getServiceXML(),cont[i],time_sel)
                if len(inittime_sel) > 1:
                    print('...verifying init times')
                    self.init_progress = ProgressWindow(self.root,total_steps=len(inittime_sel),title='Verifying init times')
                    bbox_nul = [0,0,1,1]
                    size_nul = (1,1)
                    if vert_crs:
                        if 'path' in kwargs:
                            path_old = kwargs['path']
                            kwargs['path'] = path_old[0:1]
                        bbox_nul = [20,200,10,100]
                        size_nul = (20,10)
                    # check which init time works:
                    inittime_sels = []
                    for i_init, dim_init in enumerate(inittime_sel[::-1]):
                        if self.init_progress._destroyed:
                            tkMessageBox.showwarning('Cancelled','Image canceled by user.')
                            return False, None, False
                            
                        self.init_progress.step(f'trying {dim_init}')
                        try:
                            nul = wms.getmap(layers=[cont[i]],style='default',bbox=bbox_nul,size=size_nul,transparent=True,time=time_sel,srs=srs,format='image/png',dim_init_time=dim_init,CQL_filter=cql_filter,**kwargs)
                        except:
                            nul = None
                            pass
                       # import ipdb;ipdb.set_trace()
                        if nul:
                            #print(nul.geturl())
                            inittime_sels.append(dim_init)
                        if len(inittime_sels)>0:
                            inittime_sel = inittime_sels
                            break
                    if len(inittime_sels) > 1:
                        self.init_progress._show_completion_animation(text=f'Select init time.')
                        jpop = Popup_list(inittime_sels,title='Select INIT_TIME')
                        if jpop.result is None:
                            print('INIT_TIME selection cancelled')
                            return False, None, False
                        inittime_sel_1 = inittime_sels[jpop.var.get()]
                        inittime_sel = [inittime_sel_1]
                    if vert_crs:
                        kwargs['path'] = path_old
            else:
                inittime_sel = [datetime.now().strftime('%Y-%m-%d')+'T18:00Z',
                            datetime.now().strftime('%Y-%m-%d')+'T12:00Z', 
                            datetime.now().strftime('%Y-%m-%d')+'T06:00Z',
                            datetime.now().strftime('%Y-%m-%d')+'T00:00Z',
                            (datetime.now()- timedelta(days = 1)).strftime('%Y-%m-%d')+'T18:00Z',
                            (datetime.now()- timedelta(days = 1)).strftime('%Y-%m-%d')+'T12:00Z',
                            (datetime.now()- timedelta(days = 1)).strftime('%Y-%m-%d')+'T06:00Z',
                            (datetime.now()- timedelta(days = 1)).strftime('%Y-%m-%d')+'T00:00Z',
                            time_sel]
                self.init_progress = ProgressWindow(self.root,total_steps=len(inittime_sel),title='Verifying init times')

            label = '{}: {}[{}]\n {}'.format(cont[i],wms_layer_title,kwargs.get('styles',['default'])[0],time_sel)
            if elev_sel:
                label = label+', z:{}'.format(elev_sel)
            #ylim = self.line.line.axes.get_ylim()
            #xlim = self.line.line.axes.get_xlim()
            if not ylim: ylim = self.line.m.llcrnrlat,self.line.m.urcrnrlat
            if not xlim: xlim = self.line.m.llcrnrlon,self.line.m.urcrnrlon
        except Exception as ie:
            self.root.config(cursor='')
            self.root.update()
            if hasattr(self, 'init_progress') and self.init_progress.window.winfo_exists():
                self.init_progress.close_immediately()
                
            tkMessageBox.showwarning('Sorry','Problem getting the limits and time of the image')
            #import ipdb; ipdb.set_trace()
            return False, None, False
        if not bbox: bbox = (xlim[0],ylim[0],xlim[1],ylim[1])
        #import ipdb; ipdb.set_trace()
        for i_init, dim_init in enumerate(inittime_sel):
            try:
                #print('trying the wms get map')
                if not use_init_time_fx:
                    dim_init = None
                if hasattr(self, 'init_progress') and self.init_progress.window.winfo_exists():
                    self.init_progress._show_completion_animation(text=f'Downloading {label}...',title='Downloading')
                img = wms.getmap(layers=[cont[i]],style='default',
                                  bbox=bbox, #(ylim[0],xlim[0],ylim[1],xlim[1]),
                                  size=res,
                                  transparent=True,
                                  time=time_sel,
                                  srs=srs,
                                  format='image/png',
                                  dim_init_time=dim_init,
                                  CQL_filter=cql_filter,
                                  timeout=90,**kwargs)
                if img:
                    print('Image downloaded, Init_time: '+str(dim_init))
                    label = label+', init:'+str(dim_init)
                    if printurl:
                        print(img.geturl())
                    self.init_progress._close_window()
                    break
            except Exception as ie:
                if i_init>len(inittime_sel)-2:
                    print(ie)
                    if 'img' in locals(): print(img.geturl())
                    self.root.config(cursor='')
                    self.root.update()
                    tkMessageBox.showwarning('Sorry','Problem getting the image from WMS server: '+website.split('/')[2]+'\nError: {}'.format(ie))
                    self.init_progress._close_window()
                    #website = self.wms_full_url_print(wms, layers=[cont[i]],style='default',bbox=bbox, size=res, transparent=True, time=time_sel, srs=srs, format='image/png', dim_init_time=dim_init, CQL_filter=cql_filter, timeout=90,**kwargs)
                    try:
                        print(website)
                    except:
                        pass
                    
                    return False, None, False
        try:
            legend_call = openURL(img.geturl().replace('GetMap','GetLegend'))
            geos_legend = Image.open(BytesIO(legend_call.read()))
        except:
            self.line.tb.set_message('legend image from WMS server problem')
            geos_legend = False
        
        try:
            geos = Image.open(BytesIO(img.read()))
        except Exception as ie:
            print(ie)
            try:
                r = img.read()
                if r.lower().find('invalid date')>-1:
                    self.root.config(cursor='')
                    self.root.update()
                    tkMessageBox.showwarning('Sorry','Time definition problem on server, trying again with no time set')
                    self.root.config(cursor='exchange')
                    self.root.update()
                    img = wms.getmap(layers=[cont[i]],style=['default'],
                              bbox=bbox,
                              size=res,
                              transparent=True,
                              srs=srs,
                              format='image/png',
                              CQL_filter=cql_filter,**kwargs)
                    geos = Image.open(BytesIO(img.read()))
                elif r.lower().find('property')>-1:
                    print('problem with the CQL_filter on the WMS server, retrying...')
                    img = wms.getmap(layers=[cont[i]],style=['default'],
                              bbox=bbox,
                              size=res,
                              transparent=True,
                              srs=srs,
                              format='image/png',**kwargs)
                    geos = Image.open(BytesIO(img.read()))
            except:
                self.root.config(cursor='')
                self.root.update()
                tkMessageBox.showwarning('Sorry','Problem reading the image a second time... abandonning')
                return False, None, False
        # Download any additional times selected via multi_time batch
        if _pending_times and mss_crs:
            self._mss_batch_results.append((geos, label, geos_legend))
            n_batch = len(_pending_times)
            batch_progress = ProgressWindow(self.root, total_steps=n_batch,
                title='Downloading {} more image{}'.format(n_batch, 's' if n_batch > 1 else ''))
            # Try the known-working init time first; fall back through the rest if it fails
            if use_init_time_fx and dim_init:
                init_candidates = [dim_init] + [t for t in inittime_sel if t != dim_init]
            else:
                init_candidates = [None]
            for k, t_raw in enumerate(_pending_times, 1):
                if batch_progress._destroyed:
                    print('Batch download cancelled by user')
                    break
                t_sel = t_raw
                if '/' in t_sel:
                    tss2 = t_sel.split('/')
                    t_sel = tss2[1]
                t_label_base = '{}: {}[{}]\n {}'.format(cont[i], wms_layer_title, kwargs.get('styles',['default'])[0], t_sel)
                if elev_sel: t_label_base += ', z:{}'.format(elev_sel)
                t_short = t_sel.split('T')[0] if 'T' in t_sel else t_sel
                batch_progress.status_label.config(text='Downloading {}/{}: {}'.format(k, n_batch, t_short))
                batch_progress.window.update()
                fetched = False
                for ic in init_candidates:
                    try:
                        t_img = wms.getmap(layers=[cont[i]],style='default',bbox=bbox,size=res,
                                           transparent=True,time=t_sel,srs=srs,format='image/png',
                                           dim_init_time=ic,CQL_filter=cql_filter,timeout=90,**kwargs)
                        if t_img:
                            t_label_full = t_label_base + ', init:'+str(ic)
                            if printurl: print(t_img.geturl())
                            t_geos = Image.open(BytesIO(t_img.read()))
                            try:
                                t_leg = Image.open(BytesIO(openURL(t_img.geturl().replace('GetMap','GetLegend')).read()))
                            except:
                                t_leg = False
                            self._mss_batch_results.append((t_geos, t_label_full, t_leg))
                            fetched = True
                            break
                    except Exception as t_e:
                        print('Failed to fetch time {} with init {}: {}'.format(t_sel, ic, t_e))
                if not fetched:
                    print('All init times failed for {}, skipping'.format(t_sel))
                batch_progress.step('Done {}/{}'.format(k, n_batch))
            batch_progress.close_immediately()
        return geos, label, geos_legend

    def setup_logging(self):
        #logging
        import logging
        import http.client

        # Enable low-level HTTP logging
        http.client.HTTPConnection.debuglevel = 1
        log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(log_formatter)
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(console_handler)
        logging.getLogger("urllib3").setLevel(logging.DEBUG)
        logging.getLogger("requests").setLevel(logging.DEBUG)        
    
    def wms_full_url_print(self,wms,**kwargs):
        'prints the full url from the wms call'
        methods_list = wms.getOperationByName('GetMap').methods
        base_url = None
        if not base_url and methods_list:
            base_url = methods_list[0].get('url')
        #base_url = wms.getOperationByName('GetMap').methods['Get']['url']
        wms_request = wms.getmap_options(**kwargs)

        encoded_params = urllib.parse.urlencode(wms_request)
        full_url = f"{base_url}?{encoded_params}" if "?" not in base_url else f"{base_url}&{encoded_params}"
        print(f'Error with WMS at full url: {full_url}')
        return(full_url)
        
    def verify_init_times_threaded(self, wms, cont, i, time_sel, inittime_sel, srs, cql_filter, vert_crs, kwargs):
        """
        Verify init times in a background thread.
        Returns a Queue that will contain the result.
        """
        import threading
        from queue import Queue
        result_queue = Queue()
        
        def worker():
            path_old = None
            if vert_crs and 'path' in kwargs:
                path_old = kwargs['path']
                kwargs['path'] = path_old[0:1]
            
            inittime_sels = []
            
            for i_init, dim_init in enumerate(inittime_sel):
                if hasattr(self, 'init_progress') and self.init_progress.window.winfo_exists():
                    self.root.after(0, lambda d=dim_init: self.init_progress.step(f'Trying {d}...'))
                
                try:
                    nul = wms.getmap(
                        layers=[cont[i]],
                        styles=['default'],
                        bbox=[0, 0, 1, 1],
                        size=(1, 1),
                        transparent=True,
                        time=time_sel,
                        srs=srs,
                        format='image/png',
                        dim_init_time=dim_init,
                        CQL_FILTER=cql_filter,
                        **kwargs
                    )
                    if nul:
                        inittime_sels.append(dim_init)
                except Exception as e:
                    print(f"Init time {dim_init} failed: {e}")
            
            # Restore path
            if vert_crs and path_old:
                kwargs['path'] = path_old
            
            # Handle results on main thread
            def handle_results():
                if len(inittime_sels) > 1:
                    jpop = Popup_list(inittime_sels, title='Select INIT_TIME')
                    inittime_sel_1 = inittime_sels[jpop.var.get()]
                    final_inittime_sel = [inittime_sel_1]
                elif len(inittime_sels) == 1:
                    final_inittime_sel = inittime_sels
                else:
                    final_inittime_sel = []
                    print("No valid init times found!")
                
                # Put result in queue
                result_queue.put(final_inittime_sel)
            
            self.root.after(0, handle_results)
        
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        
        return result_queue
        
    def add_wms_images(self,geos,geos_legend,name='GEOS',alpha=1.0,text='',flip=False,ylim=[],xlim=[],**kwargs):
        'adding the wms images to the plots'
        from PIL import Image
        import tkinter.messagebox as tkMessageBox
        if len(ylim)<2:
            ylim = self.line.m.llcrnrlat,self.line.m.urcrnrlat
        if len(xlim)<2:
            xlim = self.line.m.llcrnrlon,self.line.m.urcrnrlon
        try: 
            if flip:
                try:
                    imm = geos.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                except AttributeError:
                    imm = geos.transpose(Image.FLIP_TOP_BOTTOM)
            else:
                imm = geos
            self.line.addfigure_under(geos,ylim[0],xlim[0],ylim[1],xlim[1],text=text,alpha=alpha,name=name,debug=self.line.verbose,**kwargs)
        except Exception as ie:
            print(ie)
            print(ie)
            self.root.config(cursor='')
            self.root.update()
            tkMessageBox.showwarning('Sorry','Problem putting the image under plot')
            return False
            
        try:
            if geos_legend:
                self.line.addlegend_image_below(geos_legend)
        except:
            self.line.tb.set_message('WMS Legend problem')
        self.root.config(cursor='')
        self.root.update()
        return True
        
    def rm_WMS(self,name='GEOS',button=None,newcommand=None,button_text=None):
        'core of removing the WMS plots on the figure and relinking command'
        self.line.tb.set_message('Removing {} figure under'.format(name))
        try:
            self.line.m.figure_under[name].remove()
        except:
            try:
                for f in self.line.m.figure_under[name]:
                    try:
                        f.remove
                    except TypeError:
                        pass
            except TypeError:
                print('Issue removing figure under:'+name)
            except KeyError:
                print('Issue removing figure under:'+name+' - No figure there initially')
        try:
            self.line.m.figure_under_text[name].remove()
        except:
            try:
                for f in self.line.m.figure_under_text[name]:
                    try:
                        f.remove  
                    except TypeError:
                        pass
            except AttributeError:
                pass
        try:
            if type(self.line.line) is list:
                lin = self.line.line[0]
            else:
                lin = self.line.line
            lin.figure.delaxes(self.line.m.legend_axis)
            lin.figure.canvas.draw()
        except:
            self.line.tb.set_message('Removing legend problem')
        button_label = button.config()['text'][-1]
        button.config(command=newcommand,style=self.bg)
        if button_text:
            button.config(text=button_text)
        else:
            button.config(text='Add {} layer'.format(name))
        self.line.get_bg(redraw=True)
        
    def gui_rmgeos(self):
        'GUI handler for removing the GEOS forecast image, wrapper to rm_WMS'
        self.rm_WMS(name='GEOS',button=self.baddgeos,newcommand=self.gui_addgeos)
        
    def gui_rm_wms(self,name='WMS'):
        'GUI handler for removing any WMS image, wrapper to rm_WMS'
        self.rm_WMS(name=name,button=self.baddwms,newcommand=self.gui_add_any_WMS)
        
    def gui_rm_mss(self,name='MSS'):
        'GUI handler for removing MSS image, wrapper to rm_WMS'
        self.rm_WMS(name=name,button=self.baddmss,newcommand=self.gui_add_MSS)
        
    def gui_rm_SUA_WMS(self):
        'Button to add Special Use Airspace WMS layer'
        self.rm_WMS(name='SUA',button=self.baddsua,newcommand=self.gui_add_SUA_WMS,button_text='Special Use Airspace\n[USA]')
        try:
            self.rm_WMS(name='SUAactive',button=self.baddsua,newcommand=self.gui_add_SUA_WMS,button_text='Special Use Airspace\n[USA]')
        except:
            pass
        try:
            self.rm_WMS(name='SUAundef',button=self.baddsua,newcommand=self.gui_add_SUA_WMS,button_text='Special Use Airspace\n[USA]')
        except:
            pass
        self.line.get_bg(redraw=True)
            
    def gui_flt_module(self):
        'Program to load the flt_module files and select'
        try:
            from map_interactive import get_flt_modules
            from gui import Select_flt_mod
        except ModuleNotFoundError:
            from .map_interactive import get_flt_modules
            from .gui import Select_flt_mod

        
        flt_mods = get_flt_modules()
        select = Select_flt_mod(flt_mods,height=self.height)
        try:
            print('Applying the flt_module {}'.format(select.selected_flt))
            self.line.parse_flt_module_file(select.mod_path)
        except Exception as ie:
            #if not 'selected_flt' in ie: print(ie)
            print('flt_module selection cancelled',ie)
            #import pdb; pdb.set_trace()
            return
            
    def gui_get_headwind(self):
        'Interpolates to a small set of times, then pulls and calculates the headwinds from GFS for nearest forecast time'
        try:
            import GFS_interp_utils_v2 as gfs
            import map_utils as mu
        except ModuleNotFoundError:
            from . import GFS_interp_utils_v2 as gfs
            from . import map_utils as mu
        from datetime import datetime, timedelta
        import tkinter.messagebox as tkMessageBox
        
        #interpolate to a finer grid
        #fine_lon,fine_lat,fine_alt = self.line.ex.interp_points_for_profile(return_alt=True,dt=0.5)
        #fine_cum = mu.compute_cumdist(fine_lat, fine_lon)
        latlons = np.array(list(zip(self.line.ex.lat,self.line.ex.lon)))
        
        # setup the progress bar and get the url
        Progress = ProgressWindow(self.root,total_steps=100,title='Loading the GFS headwind calc')
        #url = gfs.gfs_opendap_url(datetime.now().strftime('%Y-%m-%d'))
        try:
            gfsdate,gfsutctun,targetutc = gfs.latest_gfs_cycle(self.line.ex.datestr,np.nanmean(self.line.ex.utc))
            url = gfs.fetch_gfs_partial_grib(day_str=gfsdate,hour_utc=gfsutctun,forecast_hour=targetutc,progress_cb=Progress.set_val)
        except Exception as ie:
            Progress.close_immediately()
            tkMessageBox.showwarning('Sorry',f'Problem getting url/grib file for headwinds: {ie}')
            return
        
        #now load the GFS from the external helper python
        try:
            val_time = datetime.strptime(self.line.ex.datestr,'%Y-%m-%d')+timedelta(hours=np.nanmean(self.line.ex.utc))
            res = gfs.compute_headwinds(source=url,latlons=latlons,headings_deg=None,altitudes_m=self.line.ex.alt,
                                    target_valid_time=val_time, forecast_hour=None,allow_extrapolation=True,
                                    progress_cb=Progress.set_val,cancel_cb=Progress.cancel_cb)
        except Exception as ie:
            Progress.close_immediately()
            tkMessageBox.showwarning('Sorry',f'Problem getting headwind: {ie}')
            return
            #import ipdb; ipdb.set_trace()
        
        # now remap the 
        #headwind_fine = res["headwind_ms"]
        #agg = mu.aggregate_headwind_by_segments(orig_cumdist_m=self.line.ex.cumdist,fine_cumdist_m=fine_cum,headwind_fine=headwind_fine)
        
        mean_headwind = res["headwind_ms"]
       
        # now set the excel headwinds:
        self.line.ex.headwind = mean_headwind
        self.line.ex.headwind_kts = mean_headwind*1.94384449246
        
        #print it out to excel and calculate
        self.line.ex.calculate()
        for i,labl in enumerate(self.flightlabel_arr):
            self.flightlabel_arr[i].set(f"{self.line.ex.name}    -    {self.line.ex.cumlegt[-1]:2.1f}h, {self.line.ex.cumdist_nm[-1]:4.0f}Nmi")
        self.line.ex.write_to_excel()
        Progress.close_immediately()
 
def inittime_sel_fx(xml,content,select_time):
    'Function to parse out the WMS xml for getting the init time'
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(xml,'xml')
    for l in soup.find_all('Layer'):
        if content in l.Name.text:
            selected_layer = l
    for extents in selected_layer.find_all('Extent'):
        if 'INIT_TIME' in extents.attrs['name']:
            inittime_sel = extents.text.strip().split(',')
    
    if len(inittime_sel)<1: inittime_sel = [select_time]
    return inittime_sel
            




def ask_coast_buffer_distance(default_value=12.0, default_unit="Nmi"):
    """
    Show a dialog asking for 'Coast buffer distance' and unit (Nmi/km).
    Returns:
        dist_km (float or None): distance in kilometers (or None if cancelled)
        dist_nm (float or None): distance in nautical miles (or None if cancelled)
        unit (str or None): unit chosen by user ('Nmi' or 'km', or None if cancelled)
    """
    NM_TO_KM = 1.852  # standard conversion

    # choose default numeric value in the correct unit
    if default_unit == "Nmi":
        default_entry = default_value  # default_value is in Nmi
    else:
        default_entry = default_value  # default_value is in km, but that's fine, it's just text

    dlg = ask(names=["Coast buffer distance"],choice=["Nmi", "km"],
        choice_title="Coast buffer units",title="Coast buffer distance",defaults=[default_entry])

    # If the user hits "Cancel", your Dialog won't call apply(),
    # so dlg.names_val / dlg.choice_val may not exist.
    if not hasattr(dlg, "names_val") or not hasattr(dlg, "choice_val"):
        return None, None, None
    value = dlg.names_val[0]       # numeric value typed by user
    unit = dlg.choice_val          # 'Nmi' or 'km'
    
    # Convert to both units
    if unit == "Nmi":
        dist_nm = value
        dist_km = value * NM_TO_KM
    else:  # 'km'
        dist_km = value
        dist_nm = value / NM_TO_KM

    return dist_km, dist_nm, unit
    
class Select_flt_mod(tkSimpleDialog.Dialog):
    """
       Dialog box pop up that lists the available flt_modules. 
       If possible it will show a small png of the flt_module (not done yet)
    """
    import tkinter as tk
    def __init__(self,flt_mods,title='Choose flt module',text='Select flt module:',height=1080):
        import tkinter as tk
        parent = tk._default_root
        self.flt_mods = flt_mods
        self.text = text
        self.height=height
        tkSimpleDialog.Dialog.__init__(self,parent,title)
        pass
    def body(self,master):
        import tkinter as tk
        from PIL import Image, ImageTk
        self.rbuttons = []
        self.flt = tk.StringVar()
        self.flt.set(list(self.flt_mods.keys())[0])
        tk.Label(master, text=self.text).grid(row=0)
        keys = list(self.flt_mods.keys())
        keys.sort()
        for i,l in enumerate(keys):
            try:
                im = Image.open(self.flt_mods[l]['png'])
                try:
                    resized = im.resize((60, 60), Image.Resampling.LANCZOS)
                except AttributeError:
                    resized = im.resize((60, 60), Image.ANTIALIAS)
                photo = ImageTk.PhotoImage(resized)
                try:
                    bu = tk.Radiobutton(master,text=l, variable=self.flt,value=l,image=photo,compound='left')
                    bu.photo = photo
                    self.rbuttons.append(bu)
                except Exception as io:
                    print(io)
            except:
                self.rbuttons.append(tk.Radiobutton(master,text=l, variable=self.flt,value=l))
            j = int(i*80/self.height)
            imax = int(self.height/80)
            self.rbuttons[i].grid(row=(i+1)%imax,column=j,sticky=tk.W)
        return
    def apply(self):
        self.mod_path = self.flt_mods[self.flt.get()]['path']
        self.selected_flt = self.flt.get()
        return self.mod_path 
    
class Select_flights(tkSimpleDialog.Dialog):
    """
    Purpose:
        Dialog box that loads a list of points or flights to be selected.
    Inputs:
        tkSimple.Dialog
        pt_list: list of string array in the correct positions
        title: title of dialog window
        text: text to be displayed before the checkbox selection
    Outputs:
        list of integers that are selected
    Dependencies:
        tkSimpleDialog
    MOdifications:
        written: Samuel LeBlanc, 2015-09-14, NASA Ames, Santa Cruz, CA
    """
    def __init__(self,pt_list,title='Choose flight',Text='Select points:',parent=None):
        import tkinter as tk
        if not parent:
            parent = tk._default_root
        self.pt_list = pt_list
        self.Text = Text
        tkSimpleDialog.Dialog.__init__(self,parent,title)
        pass
    
    def body(self,master):
        import tkinter.simpledialog as tkSimpleDialog
        import tkinter as tk
        self.results = []
        tk.Label(master, text=self.Text).grid(row=0)

        self.cbuttons = []
        for i,l in enumerate(self.pt_list):
            var = tk.IntVar()
            self.results.append(var)
            self.cbuttons.append(tk.Checkbutton(master,text=l, variable=var))
            self.cbuttons[i].grid(row=i+1,sticky=tk.W)

    def apply(self):
        self.result = map((lambda var: var.get()),self.results)
        return self.result

class Move_point(tkSimpleDialog.Dialog):
    """
    Purpose:
        Dialog box that gets user input for point to add
    Inputs:
        tkSimple.Dialog
        title: title of dialog box (defaults to 'New point info')
        speed: (optional) speed of plane in meters/second
    Outputs:
        distance and direction of new point
    Dependencies:
        tkSimpleDialog
    MOdifications:
        written: Samuel LeBlanc, 2015-09-14, NASA Ames, Santa Cruz, CA
        Modified: Samuel LeBlanc, 2016-06-06, NASA Ames, in Santa Cruz, CA
                  - added the speed input for calculating the distance based on time until point.
        Modified: Samuel LeBlanc, 2016-09-09, Swakopmund, Namibia
                  - added pp (principal plane) keyword for setting the bearing along the principal plane
    """
    def __init__(self,title='New point info',speed=None,pp=None):
        import tkinter as tk
        self.speed = speed
        self.pp = pp
        parent = tk._default_root
        tkSimpleDialog.Dialog.__init__(self,parent,title)
        pass
    
    def body(self,master):
        import tkinter.simpledialog as tkSimpleDialog
        import tkinter as tk
        tk.Label(master, text='Enter Distance [km]').grid(row=0)
        tk.Label(master, text='Enter Bearing, 0-360, [degrees CW from North]').grid(row=1)
        self.edist = tk.Entry(master)
        self.ebear = tk.Entry(master)
        self.edist.grid(row=0,column=1)
        self.ebear.grid(row=1,column=1)
        self.ebear.grid(row=1,column=1)
        if self.speed:
            self.speed = self.speed*3.6
            tk.Label(master,text='or').grid(row=0,column=2)
            tk.Label(master,text='Time [min]').grid(row=0,column=3)
            self.etime = tk.Entry(master)
            self.etime.grid(row=0,column=4)
        if self.pp:
            tk.Label(master,text='or PP offset').grid(row=1,column=2)
            tk.Label(master,text='Degrees').grid(row=1,column=3)
            self.epp = tk.Entry(master)
            self.epp.grid(row=1,column=4)
        return self.edist

    def apply(self):
        try:
            self.dist = float(self.edist.get())
        except:
            self.dist = float(self.speed)*float(self.etime.get())/60.0
        try:
            self.bear = float(self.ebear.get())
        except:
            self.bear = float(self.epp.get())+float(self.pp)
        return self.dist,self.bear

    def validate(self):
        try:
            self.dist = float(self.edist.get())
        except ValueError:
            if self.speed:
                try:
                    self.time = float(self.etime.get())
                except ValueError:
                    import tkinter.messagebox as tkMessageBox
                    tkMessageBox.showwarning('Bad input','Can not format distance and time values, try again')
            else:
                import tkinter.messagebox as tkMessageBox
                tkMessageBox.showwarning('Bad input','Can not format distance and time values, try again')
        try:
            self.bear = float(self.ebear.get())
        except ValueError:
            if self.pp:
                try:
                    self.bear = float(self.epp.get())+float(self.pp)
                except ValueError:
                    import tkinter.messagebox as tkMessageBox
                    tkMessageBox.showwarning('Bad input','Can not format bearing and pp values, try again')
            else:
                import tkinter.messagebox as tkMessageBox
                tkMessageBox.showwarning('Bad input','Can not format bearing and pp values, try again')
        return True

class ask(tkSimpleDialog.Dialog):
    """
    Simple class to ask to enter values for each item in names
    """
    def __init__(self,names,choice=[],choice_title=None,choice2=[],choice2_title=None,title='Enter numbers',defaults=[]):
        import tkinter as tk
        self.names = names
        self.defaults = defaults
        self.choice = choice
        self.choice_title = choice_title
        self.choice2 = choice2
        self.choice2_title = choice2_title
        parent = tk._default_root
        tkSimpleDialog.Dialog.__init__(self,parent,title)
        pass
    def body(self,master):
        import tkinter as tk
        self.radb_val = tk.StringVar()
        self.radb_val.set(self.choice[0])
        self.radbutton = []
        self.radb2_val = tk.StringVar()
        if self.choice2:
            self.radb2_val.set(self.choice2[0])
        self.radbutton2 = []
        ii = 0
        if self.choice_title:
            tk.Label(master,text=self.choice_title).grid(row=0,column=0,columnspan=2)
            ii = 1
        for i,l in enumerate(self.choice):
            self.radbutton.append(tk.Radiobutton(master,text=l,variable=self.radb_val,value=l))
            self.radbutton[i].grid(row=0+ii,column=i)
        if self.choice2_title:
            tk.Label(master,text=self.choice2_title).grid(row=1+ii,column=0,columnspan=2)
            ii = 3
        for i,l in enumerate(self.choice2):
            self.radbutton2.append(tk.Radiobutton(master,text=l,variable=self.radb2_val,value=l))
            self.radbutton2[i].grid(row=ii,column=i)
        self.fields = list(range(len(self.names)))
        for i,n in enumerate(self.names):
            tk.Label(master,text=n).grid(row=i+1+ii)
            self.fields[i] = tk.Entry(master)
            if self.defaults:
                try:
                    self.fields[i].insert(0,'{}'.format(self.defaults[i]))
                except: 
                    pass
            self.fields[i].grid(row=i+1+ii,column=1)
    def apply(self):
        self.names_val = list(range(len(self.names)))
        for i,n in enumerate(self.names):
            self.names_val[i] = float(self.fields[i].get())
        self.choice_val = self.radb_val.get()
        self.choice2_val = self.radb2_val.get()
        return self.names_val          
        
class Select_profile(tkSimpleDialog.Dialog):
    """
    Purpose:
        Dialog box that gets user input for what basemap profiles to load
        Allows changing of the plotting area and starting location
    Inputs:
        tkSimple.Dialog
        default_profiles: list of profile dict objects
        title: title of dialog box (defaults to 'Enter map defaults'
    Outputs:
        Single profile
    Dependencies:
        tkSimpleDialog
    MOdifications:
        written: Samuel LeBlanc, 2015-09-15, NASA Ames, CA
    """
    def __init__(self,default_profiles,title='Enter map defaults',
        proj_list=['PlateCarree','NorthPolarStereo','AlbersEqualArea','AzimuthalEquidistant',
        'LambertCylindrical','Mercator','Miller','Mollweide','Orthographic','Robinson','Stereographic','SouthPolarStereo','Geostationary','LambertAzimuthalEqualArea']):
        import tkinter as tk
        self.default_profiles = default_profiles
        self.profile = self.default_profiles[0]
        self.proj_list = proj_list
        self.oked = False
        parent = tk._default_root
        tkSimpleDialog.Dialog.__init__(self,parent,title)

    def body(self,master):
        import tkinter.simpledialog as tkSimpleDialog
        import tkinter as tk
        self.pname = tk.StringVar(master)
        self.pname.set(self.default_profiles[0]['Profile'])
        names = [pp['Profile'] for pp in self.default_profiles]
        tk.Label(master, text='Default Profiles:').grid(row=0)
        self.drop = tk.OptionMenu(master,self.pname,*names,command=self.set_profvalues)
        self.drop.grid(row=0,column=1,columnspan=2)
        tk.Label(master, text='Options', font="-weight bold").grid(row=1,columnspan=3)

        tk.Label(master, text='Plane Name:').grid(row=2,sticky=tk.E)
        self.name = tk.Entry(master)
        self.name.grid(row=2,column=1,columnspan=2)

        tk.Label(master, text='Start Lon:').grid(row=3,sticky=tk.E)
        self.start_lon = tk.Entry(master)
        self.start_lon.grid(row=3,column=1,columnspan=2)

        tk.Label(master, text='Start Lat:').grid(row=4,sticky=tk.E)
        self.start_lat = tk.Entry(master)
        self.start_lat.grid(row=4,column=1,columnspan=2)

        tk.Label(master, text='Longitude range:').grid(row=5,sticky=tk.E)
        self.lon0 = tk.Entry(master,width=10)
        self.lon1 = tk.Entry(master,width=10)
        self.lon0.grid(row=5,column=1)
        self.lon1.grid(row=5,column=2)

        tk.Label(master, text='Latitude range:').grid(row=6,sticky=tk.E)
        self.lat0 = tk.Entry(master,width=10)
        self.lat1 = tk.Entry(master,width=10)
        self.lat0.grid(row=6,column=1)
        self.lat1.grid(row=6,column=2)

        tk.Label(master, text='Central Lat/Lon:').grid(row=7,sticky=tk.E)
        self.lat_0 = tk.Entry(master,width=10)
        self.lon_0 = tk.Entry(master,width=10)
        self.lat_0.grid(row=7,column=1)
        self.lon_0.grid(row=7,column=2)
        
        self.start_lat = tk.Entry(master)
        self.start_lat.grid(row=4,column=1,columnspan=2)

        tk.Label(master, text='UTC Start:').grid(row=8,sticky=tk.E)
        self.start_utc = tk.Entry(master)
        self.start_utc.grid(row=8,column=1,columnspan=2)

        tk.Label(master, text='UTC conversion:').grid(row=9,sticky=tk.E)
        self.utc_convert = tk.Entry(master)
        self.utc_convert.grid(row=9,column=1,columnspan=2)

        tk.Label(master, text='Start Alt:').grid(row=10,sticky=tk.E)
        self.start_alt = tk.Entry(master)
        self.start_alt.grid(row=10,column=1,columnspan=2)
        
        tk.Label(master, text='Projection:').grid(row=11,sticky=tk.E)
        self.proj_string = tk.StringVar()
        self.proj_string.set(self.proj_list[0])
        self.proj = tk.OptionMenu(master,self.proj_string,*self.proj_list)
        self.proj.grid(row=11,column=1,columnspan=2)

        self.set_profvalues(names[0])
        return self.drop

    def set_profvalues(self,val):
        'Simple program to load the default profile values in the different entry points'
        for p in self.default_profiles:
            if p['Profile']==self.pname.get():
                self.set_val(self.name,p['Plane_name'])
                self.set_val(self.start_lon,p['Start_lon'])
                self.set_val(self.start_lat,p['Start_lat'])
                self.set_val(self.lon0,p['Lon_range'][0])
                self.set_val(self.lon1,p['Lon_range'][1])
                self.set_val(self.lat0,p['Lat_range'][0])
                self.set_val(self.lat1,p['Lat_range'][1])
                self.set_val(self.lat_0,p.get('lat_0',45.0))
                self.set_val(self.lon_0,p.get('lon_0',0.0))
                self.set_val(self.start_utc,p['UTC_start'])
                self.set_val(self.utc_convert,p['UTC_conversion'])
                self.set_val(self.start_alt,p['start_alt'])
                self.proj_string.set(p.get('proj','PlateCarree'))
                

    def set_val(self,e,val):
        'Simple program to delete the value and replace with current value'
        import tkinter as tk
        e.delete(0,tk.END)
        e.insert(tk.END,val)
    
    def apply(self):
        for p in self.default_profiles:
            if p['Profile']==self.pname.get():
                self.profile = p
        self.profile['Plane_name'] = self.name.get()
        self.profile['Start_lon'] = self.start_lon.get()
        self.profile['Start_lat'] = self.start_lat.get()
        self.profile['Lon_range'] = [self.lon0.get(),self.lon1.get()]
        self.profile['Lat_range'] = [self.lat0.get(),self.lat1.get()]
        self.profile['lon_0'] = self.lon_0.get()
        self.profile['lat_0'] = self.lat_0.get()
        self.profile['UTC_start'] = float(self.start_utc.get())
        self.profile['UTC_conversion'] = float(self.utc_convert.get())
        self.profile['start_alt'] = float(self.start_alt.get())
        self.profile['Campaign'] = self.pname.get()
        self.profile['proj'] = self.proj_string.get()
        print('..Applying selected profile')
        self.oked = True
        return self.profile
        
    def cancel(self,event=None):
        if not self.oked: self.profile = False
        super().cancel(event=event)
        return self.profile

    def check_input(self,s,isletter=False):
        'method to check if there is a number or letter in the string'
        if s:
            import re
            if isletter:
                u = '\w'
            else:
                u = '\d'
            if re.search(u,s):
                return True
            else:
                return False
        else:
            return false

    def validate(self):
        import tkinter.messagebox as tkMessageBox
        if not self.check_input(self.name.get(),1):
            tkMessageBox.showwarning('Bad input','Plane name error, try again')
            return False
        if not self.check_input(self.start_lon.get(),0):
            tkMessageBox.showwarning('Bad input','Start Lon error, try again')
            return False
        if not self.check_input(self.start_lat.get(),0):
            tkMessageBox.showwarning('Bad input','Start Lat error, try again')
            return False
        if not self.check_input(self.lon_0.get(),0):
            tkMessageBox.showwarning('Bad input','Central Lon error, try again')
            return False
        if not self.check_input(self.lat_0.get(),0):
            tkMessageBox.showwarning('Bad input','Central Lat error, try again')
            return False
        if not self.check_input(self.lon0.get(),0):
            tkMessageBox.showwarning('Bad input','Lon Range error, try again')
            return False
        if not self.check_input(self.lon1.get(),0):
            tkMessageBox.showwarning('Bad input','Lon Range error, try again')
            return False
        if not self.check_input(self.start_utc.get(),0):
            tkMessageBox.showwarning('Bad input','Start UTC error, try again')
            return False
        if not self.check_input(self.utc_convert.get(),0):
            tkMessageBox.showwarning('Bad input','UTC Conversion error, try again')
            return False
        if not self.check_input(self.start_alt.get(),0):
            tkMessageBox.showwarning('Bad input','Alt start error, try again')
            return False
        if not self.check_input(self.lat0.get(),0):
            tkMessageBox.showwarning('Bad input','Lat Range error, try again')
            return False
        if not self.check_input(self.lat1.get(),0):
            tkMessageBox.showwarning('Bad input','Lat Range error, try again')
            return False
        try:
            us = float(self.start_utc.get())
            uc = float(self.utc_convert.get())
            sa = float(self.start_alt.get())
        except ValueError:
            import tkinter.messagebox as tkMessageBox
            tkMessageBox.showwarning('Bad input','Can not format values, try again')
            return False
        return True

class Popup_list(tkSimpleDialog.Dialog):
    """
    Purpose:
        Popup box that offers selection of list
        Whatever is clicked, the window closes and returns the resulting index
    Inputs:
        arr: list of text values
        multi: (optional) if True, then enables selecting multiple lines
    Outputs:
        index value of selection
    Dependencies:
        tkinter
    MOdifications:
        written: Samuel LeBlanc, 2015-09-16, NASA Ames, CA
        Modified: Samuel LeBlanc, 2016-07-13, NASA WFF, VA
                  - made to be a subclass of the tkSimpleDialog product
        Modified: Samuel LeBlanc, 2016-08-09, Santa Cruz, CA
                  - added the multi keyword for selecting multiple possible values
    """
    def __init__(self,arr,title='Select graphics from server',Text=None,multi=False):
        import tkinter as tk
        self.arr = arr
        parent = tk._default_root
        self.multi = multi
        self.Text = Text
        tkSimpleDialog.Dialog.__init__(self,parent,title)
        
    def body(self,master):
        import tkinter as tk
        if self.Text:
            tk.Label(master, text=self.Text).pack()
        if self.multi:
            lb = tk.Listbox(master,selectmode=tk.EXTENDED)
        else:
            lb = tk.Listbox(master)
        lb.config(width=0)
        lb.config(height=20)
        for i,e in enumerate(self.arr):
            lb.insert(tk.END,e)
        master.winfo_toplevel().wm_geometry("")
        scroll = tk.Scrollbar(master)
        scroll.pack(side=tk.RIGHT,fill=tk.Y)
        lb.config(yscrollcommand=scroll.set)
        scroll.config(command=lb.yview)
        self.var = tk.IntVar(master)
        self.lb = lb
        self.lb.select_set(0)
        if not self.multi:
            lb.bind('<Double-1>',self.ok)
        self.lb.pack()
        
    def apply(self):
        if not self.multi:
            value, = self.lb.curselection()
            self.var.set(value)
            self.result = value
            #print(value)
        else:
            value = self.lb.curselection()
            self.result = map(int,value)
        return self.var.get()
        
class ask_option(tkSimpleDialog.Dialog):
    """
    program to ask to select between two options with buttons
    """
    def __init__(self,title='Select option',Text=None,button1='At End',button2='In Between\npoints',button3=None):
        import tkinter as tk
        self.b1 = button1
        self.b2 = button2
        if button3:
            self.b3 = button3
        parent = tk._default_root
        self.Text = Text
        tkSimpleDialog.Dialog.__init__(self,parent,title)
    def body(self,master):
        import tkinter as tk
        if self.Text:
            tk.Label(master, text=self.Text).pack()
    def buttonbox(self):
        import tkinter as tk
        box = tk.Frame(self)
        self.out = tk.IntVar()
        def but1():
            self.but(0)
        def but2():
            self.but(1)
        w = tk.Button(box, text=self.b1, width=10, command=but1, default=tk.ACTIVE)
        w.pack(side=tk.LEFT, padx=5, pady=5)
        w = tk.Button(box, text=self.b2, width=10, command=but2)
        w.pack(side=tk.LEFT, padx=5, pady=5)
        if hasattr(self,'b3'):
            def but3():
                self.but(2)
            w = tk.Button(box, text=self.b3, width=10, command=but3)
            w.pack(side=tk.LEFT, padx=5, pady=5)
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)
        box.pack()
    def but(self,i):
        import tkinter as tk
        self.out.set(i)
        self.ok()        
        
        
class toolbar_with_measure(NavigationToolbar2TkAgg):
    """
     - toolbar with the measurement button
    """
       
    def __init__(self, canvas, window, *args, **kwargs):
        import os
        try:
            from map_utils import midpoint
        except ModuleNotFoundError:
            from .map_utils import midpoint
        super().__init__(canvas, window, *args, **kwargs)
        
        self._measure_active = False
        self._measure_pts = []          # [(lat, lon), (lat, lon)]
        self._measure_line = None       # matplotlib line artist
        self._measure_text = None       # matplotlib text artist
        self._cid_measure_click = None
        self._cid_measure_key = None
        self._cid_measure_move = None
        self._cid_measure_draw = None

        self._measure_bg = None         # cached background (axes bbox)
        self._measure_ax = None         # axes used for measurement
        self._measure_has_first = False
        self._ignore_next_release = False
        
        ressource_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),'mpl-data') 
        toolitems = ((None, None, None, None),
                     ('Measure', 'Measure distance between 2 clicks', 'ml_measure', 'measure'))
        for text, tooltip_text, image_file, callback in toolitems:
            if text is None:
                # spacer, unhandled in Tk
                pass
            else:
                try:
                    button = self._Button(text=text, file=image_file,
                                       command=getattr(self, callback),extension='.gif') # modified extension to use gif
                except:
                    button = self._Button(text=text, image_file=os.path.join(ressource_path,image_file+'.png'),
                                       command=getattr(self, callback),toggle=True) # modified extension to use gif
                #import ipdb; ipdb.set_trace()
                self._buttons[callback] = button # modified to save button instances
                if tooltip_text is not None:
                    ToolTip.createToolTip(button, tooltip_text)
        self.bg = button.cget('bg')
        # Scrubber state (widgets built now; range/gui ref wired later via setup_scrub)
        self.g = None
        self._scrub_times = []
        self._last_scrub_snap = None
        self.time_arrow_artists = []
        self.nightshade_artist = None
        self._nightshade_enabled = True   # False when user clicks 'Add day/night'
        self._settle_after_id = None      # pending after() id for debounced settle redraw
        self._build_scrub_widgets()

    # -------------------- TIME SCRUBBER --------------------

    def _build_scrub_widgets(self):
        'Pack time scrubber into the toolbar frame: ⏱ label + ◀ + scale + ▶ + tick canvas'
        import tkinter as tk
        #tk.Label(self, text=' | ').pack(side=tk.LEFT, padx=0)
        frm = tk.Frame(self)
        frm.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=0)
        frm.columnconfigure(2, weight=1)
        self._scrub_var = tk.DoubleVar(value=0.0)
        self._scrub_lbl = tk.Label(frm, text='--:-- UTC', width=6, anchor='w',padx=0)
        self._scrub_lbl.grid(row=0, column=0, sticky='w')
        tk.Button(frm, text='◀', width=2, relief=tk.FLAT,
            command=lambda: self._step_scrub(-1)).grid(row=0, column=1, padx=(1, 0))
        self._scrub_scale = tk.Scale(frm, from_=0, to=8, orient=tk.HORIZONTAL,
            variable=self._scrub_var, showvalue=0, resolution=0.5,
            command=self._on_time_scrub)
        self._scrub_scale.grid(row=0, column=2, sticky='we')
        tk.Button(frm, text='▶', width=2, relief=tk.FLAT,
            command=lambda: self._step_scrub(+1)).grid(row=0, column=3, padx=(0, 1))
        self._scrub_tick_canvas = tk.Canvas(frm, height=10, bg='grey85', highlightthickness=0)
        #self._scrub_tm_lb = tk.Label(frm, text='⏱', width=2, anchor='w')
        #self._scrub_tm_lb. grid(row=1, column=0, sticky='w')
        self._scrub_tick_canvas.grid(row=1, column=2, columnspan=1, sticky='we',padx=1)
        self._scrub_tick_canvas.bind('<Configure>', lambda e: self.draw_ticks())
        self._scrub_frame = frm

    def setup_scrub(self, g):
        'Wire in the gui reference and set default 8-hour range from the first flight UTC'
        self.g = g
        try:
            t0 = float(self.g.line.ex.utc[0])
        except (AttributeError, IndexError, TypeError) as ie:
            print(f'*Error with setupping up time : {ie}*')
            t0 = 8.0
        self._scrub_scale.config(from_=t0, to=t0 + 8.0)
        self._scrub_var.set(t0)
        self._update_nightshade(t0)

    def _update_nightshade(self, utc_hours):
        'Replace Nightshade artist for utc_hours (alpha=0.07); clears figure_bg_cache. No-op when nightshade is toggled off.'
        if not getattr(self, '_nightshade_enabled', True):
            return
        try:
            from cartopy.feature.nightshade import Nightshade
            from datetime import datetime, timedelta
        except ImportError:
            return
        try:
            ax = self.m.ax
        except AttributeError:
            return
        if self.nightshade_artist is not None:
            try: self.nightshade_artist.remove()
            except: pass
            self.nightshade_artist = None
        try:
            datestr = self.g.line.ex.datestr
            Y, M, D = [int(s) for s in datestr.split('-')]
            dt = datetime(Y, M, D) + timedelta(hours=float(utc_hours))
        except Exception:
            dt = datetime.utcnow()
        try:
            self.nightshade_artist = ax.add_feature(Nightshade(dt, alpha=0.07))
        except Exception as e:
            print('Nightshade error: {}'.format(e))
            return
        if self.g is not None:
            self.g.figure_bg_cache.clear()

    def set_scrub_times(self, times):
        'Update registered image times; expand scale range to include them and redraw ticks'
        self._scrub_times = times
        try:
            cur_from = float(self._scrub_scale.cget('from'))
            cur_to = float(self._scrub_scale.cget('to'))
            t0 = float(self.g.line.ex.utc[0])
            flight_maxt = t0 + self.g.line.ex.cumlegt[-1]
            t_min = min([t0] + [h for h, _ in times])
            t_max = max([flight_maxt] + [h for h, _ in times])
            t_min = min(t_min, cur_from)
            t_max = max(t_max, cur_to)
            if t_min != cur_from or t_max != cur_to:
                self._scrub_scale.config(from_=t_min, to=t_max)
        except Exception:
            pass
        self.draw_ticks()

    def draw_ticks(self):
        'Redraw image-time tick marks on the scrub tick canvas'
        c = self._scrub_tick_canvas
        if c is None: return
        c.delete('all')
        if not self._scrub_times: return
        try:
            t_min = float(self._scrub_scale.cget('from'))
            t_max = float(self._scrub_scale.cget('to'))
        except: return
        if t_max <= t_min: return
        w = c.winfo_width()
        if w <= 1: return   # not yet rendered; <Configure> will re-fire
        h = c.winfo_height()
        for utc_h, nm in self._scrub_times:
            x = int((utc_h - t_min) / (t_max - t_min) * w)
            x = max(2, min(w - 2, x))
            c.create_line(x, 0, x, h, fill='steelblue', width=2)

    def _step_scrub(self, direction):
        'Advance the time scrubber to the previous (-1) or next (+1) registered image time'
        if not self._scrub_times or self._scrub_var is None: return
        curr = float(self._scrub_var.get())
        idx = min(range(len(self._scrub_times)), key=lambda i: abs(self._scrub_times[i][0] - curr))
        new_idx = max(0, min(len(self._scrub_times) - 1, idx + direction))
        new_utc = self._scrub_times[new_idx][0]
        self._last_scrub_snap = None   # force redraw even if snapped position matches
        self._scrub_var.set(new_utc)
        self._on_time_scrub(new_utc)

    def _on_time_scrub(self, value):
        'Scrubber callback: fast blit during drag; debounced full redraw (nightshade + bg rebuild) on settle'
        utc_h = float(value)
        hh = int(utc_h) % 24
        mm = int((utc_h % 1) * 60)
        try: self._scrub_lbl.config(text='{:02d}:{:02d} UTC'.format(hh, mm))
        except: pass
        snapped = round(utc_h * 2) / 2.0
        if snapped == self._last_scrub_snap: return
        self._last_scrub_snap = snapped
        if self._scrub_times and self.g is not None:
            nearest = min(self._scrub_times, key=lambda x: abs(x[0] - snapped))
            self.g._switch_figure(nearest[1])
        # Fast path: blit arrow on top of cached background without touching nightshade or bg
        self._update_time_arrow(snapped, fast=True)
        # Debounce: cancel any pending settle and schedule a new one (100 ms)
        if self._settle_after_id is not None:
            try: self._scrub_scale.after_cancel(self._settle_after_id)
            except: pass
        self._settle_after_id = self._scrub_scale.after(100, lambda: self._settle_time_arrow(snapped))

    def _update_time_arrow(self, utc_hours, fast=False):
        '''Draw a FancyArrowPatch for every flight at utc_hours.
        fast=True: blit arrows on top of the existing cached bg (no nightshade update, no bg rebuild).
        fast=False: full path — update nightshade, rebuild bg cache, then blit.'''
        import numpy as np
        import cartopy.crs as ccrs
        from matplotlib.patches import FancyArrowPatch
        for artist in self.time_arrow_artists:
            try: artist.remove()
            except: pass
        self.time_arrow_artists = []
        if self.g is None: return
        lb = self.g.line  # LineBuilder instance
        try:
            from map_utils import midpoint, spherical_dist
        except ModuleNotFoundError:
            from .map_utils import midpoint, spherical_dist

        def _bisect(lo0, la0, u0, lo1, la1, u1, levels):
            'Recursively bisect a geodetic leg; returns (lons, lats, utcs) lists'
            if levels <= 0:
                return [lo0, lo1], [la0, la1], [u0, u1]
            lom, lam = midpoint((lo0, la0), (lo1, la1))
            um = (u0 + u1) / 2.0
            ll, lal, ul = _bisect(lo0, la0, u0, lom, lam, um, levels - 1)
            lr, lar, ur = _bisect(lom, lam, um, lo1, la1, u1, levels - 1)
            return ll[:-1] + lr, lal[:-1] + lar, ul[:-1] + ur

        src = ccrs.PlateCarree()
        proj = self.m.ax.projection
        utc_h = float(utc_hours)
        dt = 1.0 / 30.0  # 2-min lookback gives local tangent direction

        ex_list = getattr(lb, 'ex_arr', None) or [lb.ex]
        for idx, ex in enumerate(ex_list):
            try:
                uu = ex.utc.astype(float)
                laa = ex.lat.astype(float)
                loo = ex.lon.astype(float)
                if len(uu) < 2: continue
                if utc_h < uu[0] or utc_h > uu[-1]: continue

                lons_d, lats_d, utcs_d = [loo[0]], [laa[0]], [uu[0]]
                for i in range(len(uu) - 1):
                    d = float(spherical_dist([laa[i], loo[i]], [laa[i+1], loo[i+1]]))
                    levels = max(0, int(np.ceil(np.log2(max(d / 75.0, 1.0)))))
                    ll, lal, ul = _bisect(loo[i], laa[i], uu[i], loo[i+1], laa[i+1], uu[i+1], levels)
                    lons_d.extend(ll[1:])
                    lats_d.extend(lal[1:])
                    utcs_d.extend(ul[1:])

                utcs_d = np.array(utcs_d)
                lats_d = np.array(lats_d)
                lons_d = np.array(lons_d)

                lat_to = float(np.interp(utc_h, utcs_d, lats_d))
                lon_to = float(np.interp(utc_h, utcs_d, lons_d))
                t_from = max(float(utcs_d[0]), utc_h - dt)
                lat_from = float(np.interp(t_from, utcs_d, lats_d))
                lon_from = float(np.interp(t_from, utcs_d, lons_d))
                if abs(lon_to - lon_from) < 1e-7 and abs(lat_to - lat_from) < 1e-7: continue

                try:
                    arrow_color = self.g.colors[idx]
                except (IndexError, AttributeError, TypeError):
                    arrow_color = getattr(ex, 'color', 'yellow')

                x_from, y_from = proj.transform_point(lon_from, lat_from, src)
                x_to, y_to = proj.transform_point(lon_to, lat_to, src)
                arrow = FancyArrowPatch(
                    (x_from, y_from), (x_to, y_to),
                    arrowstyle='->', mutation_scale=40,
                    color=arrow_color, linewidth=2.5, zorder=15)
                self.m.ax.add_patch(arrow)
                self.time_arrow_artists.append(arrow)
            except Exception as e:
                print('Problem drawing time arrow for flight {}: {}'.format(idx, e))
        try:
            if fast:
                # Blit arrows on top of the existing cached bg — no canvas.draw()
                lb.draw_canvas(extra_points=self.time_arrow_artists)
            else:
                self._update_nightshade(utc_hours)
                lb.get_bg(redraw=True)
                lb.draw_canvas()
        except: pass

    def _settle_time_arrow(self, utc_hours):
        'Debounced settle: rebuild nightshade + bg cache after scrub drag ends'
        self._settle_after_id = None
        self._update_time_arrow(utc_hours, fast=False)

    # -------------------- MEASURE TOOL --------------------
    def measure(self, *args):
        """Toggle click-to-measure between two points."""
        # If turning on: ensure pan/zoom are off
        turning_on = not self._measure_active
        if turning_on:
            if self.mode == 'PAN':
                super(toolbar_with_measure, self).pan()
                self._buttons['pan'].config(bg=self.bg)
            if self.mode == 'ZOOM':
                super(toolbar_with_measure, self).zoom()
                self._buttons['zoom'].config(bg=self.bg)
            self._activate_measure()
            self.mode = 'MEASURE'
        else:
            self._deactivate_measure()

    def _activate_measure(self):
        self._ignore_next_release = False
        self._measure_active = True
        self._measure_pts.clear()
        self._clear_measure_artists()
        self._measure_has_first = False
        self._measure_bg = None
        self._measure_ax = None
        self._buttons['measure'].config(bg='dark grey')
        #self._buttons['measure'].toggle()
        self.message.set("Measure: click 2 points (ESC to cancel, right-click to clear)")
       
        self._cid_measure_click = self.canvas.mpl_connect('button_press_event', self._on_measure_click)
        self._cid_measure_move  = self.canvas.mpl_connect('motion_notify_event', self._on_measure_move)
        self._cid_measure_draw  = self.canvas.mpl_connect('draw_event', self._on_measure_draw)
        self._cid_measure_key = self.canvas.mpl_connect('key_press_event', self._on_measure_key)
        self.update()

    def _deactivate_measure(self):
        if not self._measure_active:
            return
        self._measure_active = False
        self._disconnect_measure()
        self._buttons['measure'].config(bg=self.bg)
        self._buttons['measure'].toggle()
        self.message.set("")
        self._measure_bg = None
        self._measure_ax = None
        self._measure_has_first = False
        self._measure_pts.clear()
        self._clear_measure_artists()
        self._ignore_next_release = True
        self.canvas.draw_idle()
        self.mode = ''
        self.update()

    def _disconnect_measure(self):        
        for attr in ('_cid_measure_click', '_cid_measure_move', '_cid_measure_key', '_cid_measure_draw'):
            cid = getattr(self, attr)
            if cid is not None:
                self.canvas.mpl_disconnect(cid)
                setattr(self, attr, None)
        try:
            self.line.connect()
        except AttributeError:
            pass
    
    def _on_measure_draw(self, event):
        # view changed -> cached background invalid
        self._measure_bg = None
            
    def _on_measure_key(self, event):
        # ESC cancels current measurement (keeps tool on)
        if event.key == 'escape':
            self._measure_pts.clear()
            self._clear_measure_artists()
            self.message.set("Measure: click 2 points (ESC to cancel, right-click to clear)")
            self.canvas.draw_idle()
            self._measure_has_first = False
            self._measure_bg = None
            
    def _ensure_measure_artists(self, ax):
        """Create animated artists once."""
        if self._measure_line is None:
            # create in lon/lat space with your CRS transform
            (self._measure_line,) = self.m.plot([0, 0], [0, 0],
                                                linestyle='-', marker='v',
                                                transform=self.m.merc)
            self._measure_line.set_animated(True)
            self._measure_line.set_visible(False)

        if self._measure_text is None:
            self._measure_text = self.m.text(0, 0, "",
                                             ha='left', va='bottom',
                                             transform=self.m.merc)
            self._measure_text.set_animated(True)
            self._measure_text.set_visible(False)

        self._measure_ax = ax
            
    def _cache_background(self, ax):
        # One full draw to create renderer + paint base map;
        # then cache the axes region behind the animated artists.
        self.canvas.draw()
        self._measure_bg = self.canvas.copy_from_bbox(ax.bbox)
        
    def _update_measure_artists(self, lat0, lon0, lat1, lon1, km):
        self._measure_line.set_data([lon0, lon1], [lat0, lat1])
        mid_lon = (lon0 + lon1) * 0.5
        mid_lat = (lat0 + lat1) * 0.5
        self._measure_text.set_position((mid_lon, mid_lat))
        self._measure_text.set_text(f"{km:.2f} km")

        self._measure_line.set_visible(True)
        self._measure_text.set_visible(True)
            
    def _on_measure_click(self, event):
        if not self._measure_active or event.inaxes is None:
            return
        if event.xdata is None or event.ydata is None:
            return

        # Right-click clears current measurement (keeps tool on)
        if getattr(event, "button", None) == 3:
            self._measure_pts.clear()
            self._measure_has_first = False
            self._measure_bg = None
            self._clear_measure_artists()
            self.message.set("Measure: click 2 points (ESC to cancel, right-click to clear)")
            self.canvas.draw_idle()
            return

        x = float(event.xdata)
        y = float(event.ydata)
        lon,lat = self.m.convert_latlon(x,y)
        self._measure_pts.append((lat, lon))

        if not self._measure_has_first:
            self._measure_pts = [(lat, lon)]
            self._measure_has_first = True

            ax = event.inaxes
            self._ensure_measure_artists(ax)
            self._measure_bg = None  # force recache on first move

            self.message.set(f"First point set (lat={lat:.4f}, lon={lon:.4f}). Move mouse…")
            return

        # We have two points -> compute distance and draw
        lat0, lon0 = self._measure_pts[0]
        lat1, lon1 = lat, lon
        km = spherical_dist([lat0, lon0], [lat1, lon1])  
        # Ensure artists exist and update to final state
        self._ensure_measure_artists(event.inaxes)
        self._update_measure_artists(lat0, lon0, lat1, lon1, km)

        self.message.set(f"Distance: {km:.2f} km  (click new first point to re-measure)")
        self.canvas.draw_idle()   # commit final artists into the canvas

        # Reset for next measurement
        self._measure_pts.clear()
        self._measure_has_first = False
        self._measure_bg = None
        self.measure()
        
    def _on_measure_move(self, event):
        if (not self._measure_active) or (not self._measure_has_first) or (event.inaxes is None):
            return
        if event.xdata is None or event.ydata is None:
            return

        ax = event.inaxes
        self._ensure_measure_artists(ax)

        # Cache background once per view
        if self._measure_bg is None or self._measure_ax is not ax:
            self._measure_ax = ax
            self._cache_background(ax)

        x = float(event.xdata)
        y = float(event.ydata)
        lon1, lat1 = self.m.convert_latlon(x, y)

        lat0, lon0 = self._measure_pts[0]
        km = spherical_dist([lat0, lon0], [lat1, lon1])

        # BLIT: restore -> draw artists -> blit bbox
        self.canvas.restore_region(self._measure_bg)
        self._update_measure_artists(lat0, lon0, lat1, lon1, km)

        ax.draw_artist(self._measure_line)
        ax.draw_artist(self._measure_text)
        self.canvas.blit(ax.bbox)
        
    def _clear_measure_artists(self):
        if self._measure_line is not None:
            try:
                self._measure_line.remove()
            except Exception:
                pass
            self._measure_line = None
        if self._measure_text is not None:
            try:
                self._measure_text.remove()
            except Exception:
                pass
            self._measure_text = None

            
try:
    from map_utils import spherical_dist
except ModuleNotFoundError:
    from .map_utils import spherical_dist
    
class custom_toolbar(NavigationToolbar2TkAgg):
    """
    Custom set of toolbar points, based on the NavigationToolbar2TkAgg
    
     - removes the configure subplots_adjust
     - makes the buttons become grey when selected, and ungray when deselected
    """


    # Icons for the toolbar used from Minicons Free Vector Icons Pack fround at: www.webalys.com/minicons
    toolitems = (
        ('Home', 'Reset original view', 'ml_home', 'home'),
        ('Back', 'Back to  previous view', 'ml_back', 'back'),
        ('Forward', 'Forward to next view', 'ml_forward', 'forward'),
        (None, None, None, None),
        ('Pan', 'Pan axes with left mouse, zoom with right', 'ml_pan', 'pan'),
        ('Zoom', 'Zoom to rectangle', 'ml_zoom', 'zoom'),
        (None, None, None, None),
        (None, None, None, None),
        ('Measure', 'Measure distance between 2 clicks', 'ml_measure', 'measure'),
        (None, None, None, None),
        ('Save', 'Save the figure', 'ml_save', 'save_figure'),
      )
            
    #def __init__(self, canvas, window, *args, **kwargs):
    #    super().__init__(canvas, window, *args, **kwargs)
    #    self._measure_active = False
    #    self._measure_pts = []          # [(lat, lon), (lat, lon)]
    #    self._measure_line = None       # matplotlib line artist
    #    self._measure_text = None       # matplotlib text artist
    #    self._cid_measure_click = None
    #    self._cid_measure_key = None
                 
    def zoom(self, *args):
        'decorator for the zoom function'
        super(custom_toolbar,self).zoom(*args)
        if self.mode=='ZOOM':
            self._deactivate_measure()
            self.buttons['zoom'].config(bg='dark grey')
            self.buttons['pan'].config(bg=self.bg)
        else:
            self.buttons['zoom'].config(bg=self.bg)
        s = 'zoom_event'
        event = Event(s, self)
        self.canvas.callbacks.process(s, event)
        
    def release_zoom(self, event):
        super(custom_toolbar,self).release_zoom(event)
        s = 'zoom_event'
        event1 = Event(s, self)
        self.canvas.callbacks.process(s, event1)
        
    def back(self, *args):
        super(custom_toolbar,self).back(*args)
        s = 'back_event'
        event = Event(s, self)
        self.canvas.callbacks.process(s, event)
        
    def forward(self, *args):
        super(custom_toolbar,self).forward(*args)
        s = 'forward_event'
        event = Event(s, self)
        self.canvas.callbacks.process(s, event)

    def pan(self, *args):
        'decorator for the pan function'
        super(custom_toolbar,self).pan(*args)
        if self.mode=='PAN':
            self._deactivate_measure()
            self.buttons['pan'].config(bg='dark grey')
            self.buttons['zoom'].config(bg=self.bg)
        else:
            self.buttons['pan'].config(bg=self.bg)
        s = 'pan_event'
        event = Event(s, self)
        self.canvas.callbacks.process(s, event)
        
    # -------------------- MEASURE TOOL --------------------
    def measure(self, *args):
        """Toggle click-to-measure between two points."""
        # If turning on: ensure pan/zoom are off
        turning_on = not self._measure_active
        if turning_on:
            if self.mode == 'PAN':
                super(custom_toolbar, self).pan()
                self.buttons['pan'].config(bg=self.bg)
            if self.mode == 'ZOOM':
                super(custom_toolbar, self).zoom()
                self.buttons['zoom'].config(bg=self.bg)
            self._activate_measure()
            self.mode = 'MEASURE'
        else:
            self._deactivate_measure()

    def _activate_measure(self):
        self._measure_active = True
        self._measure_pts.clear()
        self._clear_measure_artists()
        self.buttons['measure'].config(bg='dark grey')
        self.message.set("Measure: click 2 points (ESC to cancel, right-click to clear)")

        self._cid_measure_click = self.canvas.mpl_connect('button_press_event', self._on_measure_click)
        self._cid_measure_key = self.canvas.mpl_connect('key_press_event', self._on_measure_key)

    def _deactivate_measure(self):
        if not self._measure_active:
            return
        self._measure_active = False
        self._disconnect_measure()
        self.buttons['measure'].config(bg=self.bg)
        self.message.set("")

    def _disconnect_measure(self):
        if self._cid_measure_click is not None:
            self.canvas.mpl_disconnect(self._cid_measure_click)
            self._cid_measure_click = None
        if self._cid_measure_key is not None:
            self.canvas.mpl_disconnect(self._cid_measure_key)
            self._cid_measure_key = None
            
    def _on_measure_key(self, event):
        # ESC cancels current measurement (keeps tool on)
        if event.key == 'escape':
            self._measure_pts.clear()
            self._clear_measure_artists()
            self.message.set("Measure: click 2 points (ESC to cancel, right-click to clear)")
            self.canvas.draw_idle()
            
    def _on_measure_click(self, event):
        if not self._measure_active or event.inaxes is None:
            return
        if event.xdata is None or event.ydata is None:
            return

        # Right-click clears current measurement (keeps tool on)
        if getattr(event, "button", None) == 3:
            self._measure_pts.clear()
            self._clear_measure_artists()
            self.message.set("Measure: click 2 points (ESC to cancel, right-click to clear)")
            self.canvas.draw_idle()
            return

        x = float(event.xdata)
        y = float(event.ydata)
        lon,lat = self.m.convert_latlon(x,y)
        self._measure_pts.append((lat, lon))

        if len(self._measure_pts) == 1:
            self.message.set(f"Measure: first point set (lat={lat:.4f}, lon={lon:.4f}). Click second point…")
            return

        # We have two points -> compute distance and draw
        (lat0, lon0), (lat1, lon1) = self._measure_pts[:2]
        km = spherical_dist([lat0, lon0], [lat1, lon1])  # your existing function

        ax = event.inaxes
        self._clear_measure_artists()

        # line
        (self._measure_line,) = ax.plot([lon0, lon1], [lat0, lat1], linestyle='-', marker='o')

        # label near midpoint
        mid_lon = (lon0 + lon1) * 0.5
        mid_lat = (lat0 + lat1) * 0.5
        self._measure_text = ax.text(mid_lon, mid_lat, f"{km:.2f} km", ha='left', va='bottom')

        self.message.set(f"Distance: {km:.2f} km  (click new first point to re-measure)")
        self.canvas.draw_idle()

        # Reset for next measurement (keep tool active)
        self._measure_pts.clear()
        
    def _clear_measure_artists(self):
        if self._measure_line is not None:
            try: self._measure_line.remove()
            except Exception: pass
            self._measure_line = None
        if self._measure_text is not None:
            try: self._measure_text.remove()
            except Exception: pass
            self._measure_text = None
            
            
    def _init_toolbar(self):
        import os
        ressource_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),'mpl-data') 
        xmin, xmax = self.canvas.figure.bbox.intervalx
        height, width = 50, xmax-xmin
        Tk.Frame.__init__(self, master=self.window,
                          width=int(width), height=int(height),
                          borderwidth=2)
        self._measure_active = False
        self._measure_pts = []          # [(lat, lon), (lat, lon)]
        self._measure_line = None       # matplotlib line artist
        self._measure_text = None       # matplotlib text artist
        self._cid_measure_click = None
        self._cid_measure_key = None
        self.update()  # Make axes menu
        print('in custom toolbar')
        self.buttons = {}
        for text, tooltip_text, image_file, callback in self.toolitems:
            if text is None:
                # spacer, unhandled in Tk
                pass
            else:
                try:
                    button = self._Button(text=text, file=image_file,
                                       command=getattr(self, callback),extension='.gif') # modified extension to use gif
                    print(image_file, 'gif')
                except:
                    button = self._Button(text=text, image_file=os.path.join(ressource_path,image_file+'.png'),
                                       command=getattr(self, callback),toggle=True) # modified extension to use gif
                    print(image_file, 'png')
                self.buttons[callback] = button # modified to save button instances
                if tooltip_text is not None:
                    ToolTip.createToolTip(button, tooltip_text)
        self.bg = button.cget('bg')
        self.message = Tk.StringVar(master=self)
        self._message_label = Tk.Label(master=self, textvariable=self.message)
        self._message_label.pack(side=Tk.RIGHT)
        self.pack(side=Tk.BOTTOM, fill=Tk.X)    
        
    def home(self,*args):
        'home function that will be used to overwrite the current home button'
        try:
            self.line.bg = None   # invalidate stale blit buffer before view reset
        except AttributeError:
            pass
        super(custom_toolbar,self).home(*args)
        s = 'home_event'
        event = Event(s, self)
        try:
            self.canvas.callbacks.process(s, event)
        except:
            print('Problem with home button')

def gui_file_select_fx(ext='*',
                       ftype=[('Excel 1997-2003','*.xls'),('Excel','*.xlsx'),
                           ('Kml','*.kml'),('All files','*.*')]):
    """
    Simple gui file select program. Uses TKinter for interface, returns full path
    """
    from tkinter import Tk
    from tkinter.filedialog import askopenfilename
    from os.path import abspath
    Tk().withdraw() # we don't want a full GUI, so keep the root window from appearing
    filename = askopenfilename(defaultextension=ext,filetypes=ftype) # show an "Open" dialog box and return the path to the selected file
    if filename:
        filename = abspath(filename)
    return filename

import tkinter as tk
class CoordinateProjectionDialog(tkSimpleDialog.Dialog):
    """Custom dialog for entering coordinates and projection information"""
    
    
    def __init__(self, parent, title="Image Coordinates and Projection"):
        self.result = None
        super().__init__(parent, title)
    
    def body(self, master):
        """Create dialog body. Return widget that should have initial focus."""
        
        # Main frame
        main_frame = ttk.Frame(master, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Coordinates section
        coords_frame = ttk.LabelFrame(main_frame, text="Image Coordinates", padding="5")
        coords_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Lower Left coordinates
        ttk.Label(coords_frame, text="Lower Left:").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(coords_frame, text="Latitude/Y:").grid(row=1, column=0, sticky=tk.W, padx=(10, 5))
        self.ll_lat_var = tk.DoubleVar()
        self.ll_lat_entry = ttk.Entry(coords_frame, textvariable=self.ll_lat_var, width=15)
        self.ll_lat_entry.grid(row=1, column=1, sticky=tk.W, padx=(0, 10))
        
        ttk.Label(coords_frame, text="Longitude/X:").grid(row=2, column=0, sticky=tk.W, padx=(10, 5))
        self.ll_lon_var = tk.DoubleVar()
        self.ll_lon_entry = ttk.Entry(coords_frame, textvariable=self.ll_lon_var, width=15)
        self.ll_lon_entry.grid(row=2, column=1, sticky=tk.W, padx=(0, 10))
        
        # Upper Right coordinates
        ttk.Label(coords_frame, text="Upper Right:").grid(row=0, column=2, columnspan=2, sticky=tk.W, pady=(0, 5), padx=(20, 0))
        
        ttk.Label(coords_frame, text="Latitude/Y:").grid(row=1, column=2, sticky=tk.W, padx=(30, 5))
        self.ur_lat_var = tk.DoubleVar()
        self.ur_lat_entry = ttk.Entry(coords_frame, textvariable=self.ur_lat_var, width=15)
        self.ur_lat_entry.grid(row=1, column=3, sticky=tk.W)
        
        ttk.Label(coords_frame, text="Longitude/X:").grid(row=2, column=2, sticky=tk.W, padx=(30, 5))
        self.ur_lon_var = tk.DoubleVar()
        self.ur_lon_entry = ttk.Entry(coords_frame, textvariable=self.ur_lon_var, width=15)
        self.ur_lon_entry.grid(row=2, column=3, sticky=tk.W)
        
        # Coordinate type
        coord_type_frame = ttk.Frame(coords_frame)
        coord_type_frame.grid(row=3, column=0, columnspan=4, pady=(10, 0), sticky=tk.W)
        
        ttk.Label(coord_type_frame, text="Coordinates are:").grid(row=0, column=0, sticky=tk.W)
        self.coord_type_var = tk.StringVar(value="geographic")
        coord_geographic = ttk.Radiobutton(coord_type_frame, text="Geographic (Lat/Lon)", 
                                         variable=self.coord_type_var, value="geographic")
        coord_geographic.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        coord_projected = ttk.Radiobutton(coord_type_frame, text="Projected (meters/units)", 
                                        variable=self.coord_type_var, value="projected")
        coord_projected.grid(row=0, column=2, sticky=tk.W, padx=(10, 0))
        
        # Projection section
        proj_frame = ttk.LabelFrame(main_frame, text="Projection Information", padding="5")
        proj_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Projection type dropdown
        ttk.Label(proj_frame, text="Projection Type:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.proj_type_var = tk.StringVar()
        self.proj_type_combo = ttk.Combobox(proj_frame, textvariable=self.proj_type_var, 
                                          values=["platecarree", "mercator", "stereographic", 
                                                "lambert_conformal",  "lambert_azimuthal_equal_area", "utm", "custom"], 
                                          state="readonly", width=20)
        self.proj_type_combo.grid(row=0, column=1, sticky=tk.W, pady=(0, 5))
        self.proj_type_combo.bind('<<ComboboxSelected>>', self.on_projection_change)
        self.proj_type_combo.set("platecarree")  # Default
        
        # Dynamic projection parameters frame
        self.proj_params_frame = ttk.Frame(proj_frame)
        self.proj_params_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Initialize projection parameter widgets
        self.proj_param_vars = {}
        self.proj_param_widgets = {}
        
        # Initial projection parameters display
        self.update_projection_parameters()
        
        return self.ll_lat_entry  # Initial focus
    
    def on_projection_change(self, event=None):
        """Handle projection type change"""
        self.update_projection_parameters()
    
    def update_projection_parameters(self):
        """Update the projection parameters based on selected projection"""
        # Clear existing parameter widgets
        for widget in self.proj_param_widgets.values():
            if isinstance(widget, (list, tuple)):
                for w in widget:
                    w.destroy()
            else:
                widget.destroy()
        self.proj_param_widgets.clear()
        self.proj_param_vars.clear()
        
        proj_type = self.proj_type_var.get()
        row = 0
        
        if proj_type == "platecarree":
            # Central longitude
            ttk.Label(self.proj_params_frame, text="Central Longitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_longitude'] = tk.DoubleVar(value=0.0)
            entry = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_longitude'], width=10)
            entry.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            self.proj_param_widgets['central_longitude'] = entry
            
        elif proj_type == "mercator":
            # Central longitude
            ttk.Label(self.proj_params_frame, text="Central Longitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_longitude'] = tk.DoubleVar(value=0.0)
            entry = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_longitude'], width=10)
            entry.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            self.proj_param_widgets['central_longitude'] = entry
            
        elif proj_type == "stereographic":
            # Central latitude
            ttk.Label(self.proj_params_frame, text="Central Latitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_latitude'] = tk.DoubleVar(value=90.0)
            entry1 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_latitude'], width=10)
            entry1.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # Central longitude
            row += 1
            ttk.Label(self.proj_params_frame, text="Central Longitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_longitude'] = tk.DoubleVar(value=0.0)
            entry2 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_longitude'], width=10)
            entry2.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            self.proj_param_widgets['stereographic'] = [entry1, entry2]
            
        elif proj_type == "lambert_conformal":
            # Central latitude
            ttk.Label(self.proj_params_frame, text="Central Latitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_latitude'] = tk.DoubleVar(value=39.0)
            entry1 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_latitude'], width=10)
            entry1.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # Central longitude
            row += 1
            ttk.Label(self.proj_params_frame, text="Central Longitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_longitude'] = tk.DoubleVar(value=-96.0)
            entry2 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_longitude'], width=10)
            entry2.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # Standard parallels
            row += 1
            ttk.Label(self.proj_params_frame, text="Standard Parallel 1:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['std_parallel_1'] = tk.DoubleVar(value=33.0)
            entry3 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['std_parallel_1'], width=10)
            entry3.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            row += 1
            ttk.Label(self.proj_params_frame, text="Standard Parallel 2:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['std_parallel_2'] = tk.DoubleVar(value=45.0)
            entry4 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['std_parallel_2'], width=10)
            entry4.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            self.proj_param_widgets['lambert_conformal'] = [entry1, entry2, entry3, entry4]
        elif proj_type == "lambert_azimuthal_equal_area":
            # Central latitude
            ttk.Label(self.proj_params_frame, text="Central Latitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_latitude'] = tk.DoubleVar(value=0.0)
            entry1 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_latitude'], width=10)
            entry1.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # Central longitude
            row += 1
            ttk.Label(self.proj_params_frame, text="Central Longitude:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['central_longitude'] = tk.DoubleVar(value=0.0)
            entry2 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['central_longitude'], width=10)
            entry2.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # False easting
            row += 1
            ttk.Label(self.proj_params_frame, text="False Easting:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['false_easting'] = tk.DoubleVar(value=0.0)
            entry3 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['false_easting'], width=10)
            entry3.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # False northing
            row += 1
            ttk.Label(self.proj_params_frame, text="False Northing:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['false_northing'] = tk.DoubleVar(value=0.0)
            entry4 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['false_northing'], width=10)
            entry4.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # Globe radius (optional)
            row += 1
            ttk.Label(self.proj_params_frame, text="Globe Radius (optional):").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['globe_radius'] = tk.DoubleVar(value=1.0)
            entry5 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['globe_radius'], width=10)
            entry5.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            self.proj_param_widgets['lambert_azimuthal'] = [entry1, entry2, entry3, entry4, entry5]

        elif proj_type == "utm":
            # Zone number
            ttk.Label(self.proj_params_frame, text="UTM Zone:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['zone'] = tk.IntVar(value=33)
            entry1 = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['zone'], width=10)
            entry1.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            
            # Hemisphere
            row += 1
            ttk.Label(self.proj_params_frame, text="Hemisphere:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['hemisphere'] = tk.StringVar(value="northern")
            combo = ttk.Combobox(self.proj_params_frame, textvariable=self.proj_param_vars['hemisphere'],
                               values=["northern", "southern"], state="readonly", width=8)
            combo.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            combo.set("northern")
            
            self.proj_param_widgets['utm'] = [entry1, combo]
            
        elif proj_type == "custom":
            # Custom projection string
            ttk.Label(self.proj_params_frame, text="Custom Projection:").grid(row=row, column=0, sticky=tk.W, pady=2)
            self.proj_param_vars['custom_string'] = tk.StringVar()
            entry = ttk.Entry(self.proj_params_frame, textvariable=self.proj_param_vars['custom_string'], width=30)
            entry.grid(row=row, column=1, sticky=tk.W, padx=(5, 0), pady=2)
            self.proj_param_widgets['custom'] = entry
    
    def validate(self):
        """Validate the input values"""
        try:
            # Validate coordinates
            ll_lat = self.ll_lat_var.get()
            ll_lon = self.ll_lon_var.get()
            ur_lat = self.ur_lat_var.get()
            ur_lon = self.ur_lon_var.get()
            
            # Basic validation - can be expanded
            if self.coord_type_var.get() == "geographic":
                if not (-90 <= ll_lat <= 90) or not (-90 <= ur_lat <= 90):
                    tk.messagebox.showerror("Invalid Input", "Latitude values must be between -90 and 90 degrees")
                    return 0
                if not (-180 <= ll_lon <= 180) or not (-180 <= ur_lon <= 180):
                    tk.messagebox.showerror("Invalid Input", "Longitude values must be between -180 and 180 degrees")
                    return 0
            
            # Validate projection-specific parameters
            proj_type = self.proj_type_var.get()
            if proj_type == "utm":
                zone = self.proj_param_vars['zone'].get()
                if not (1 <= zone <= 60):
                    tk.messagebox.showerror("Invalid Input", "UTM zone must be between 1 and 60")
                    return 0
            
            return 1
            
        except tk.TclError:
            tk.messagebox.showerror("Invalid Input", "Please enter valid numeric values")
            return 0
    
    def apply(self):
        """Process the data when OK is pressed"""
        # Get coordinates
        coordinates = {
            'll_lat': self.ll_lat_var.get(),
            'll_lon': self.ll_lon_var.get(),
            'ur_lat': self.ur_lat_var.get(),
            'ur_lon': self.ur_lon_var.get(),
        }
        
        # Get coordinate type
        coords_are_geographic = self.coord_type_var.get() == "geographic"
        
        # Get projection information
        proj_type = self.proj_type_var.get()
        projection = {"type": proj_type}
        
        # Add projection-specific parameters
        if proj_type == "platecarree":
            projection["central_longitude"] = self.proj_param_vars['central_longitude'].get()
        elif proj_type == "mercator":
            projection["central_longitude"] = self.proj_param_vars['central_longitude'].get()
        elif proj_type == "stereographic":
            projection["central_latitude"] = self.proj_param_vars['central_latitude'].get()
            projection["central_longitude"] = self.proj_param_vars['central_longitude'].get()
        elif proj_type == "lambert_conformal":
            projection["central_latitude"] = self.proj_param_vars['central_latitude'].get()
            projection["central_longitude"] = self.proj_param_vars['central_longitude'].get()
            projection["standard_parallels"] = [
                self.proj_param_vars['std_parallel_1'].get(),
                self.proj_param_vars['std_parallel_2'].get()
            ]
        elif proj_type == "lambert_azimuthal_equal_area":
            projection["central_latitude"] = self.proj_param_vars['central_latitude'].get()
            projection["central_longitude"] = self.proj_param_vars['central_longitude'].get()
            projection["false_easting"] = self.proj_param_vars['false_easting'].get()
            projection["false_northing"] = self.proj_param_vars['false_northing'].get()
            globe_radius = self.proj_param_vars['globe_radius'].get()
            if globe_radius != 1.0:  # Only include if not default
                projection["globe_radius"] = globe_radius
        elif proj_type == "utm":
            projection["zone"] = self.proj_param_vars['zone'].get()
            projection["southern_hemisphere"] = self.proj_param_vars['hemisphere'].get() == "southern"
        elif proj_type == "custom":
            projection = self.proj_param_vars['custom_string'].get()
        
        # Store result
        self.result = {
            'coordinates': coordinates,
            'coordinates_are_geographic': coords_are_geographic,
            'projection': projection
        }

import time
import threading

class ProgressWindow:
    def __init__(self, parent, total_steps, title="Progress",xsize=260,ysize=140):
        """
        Create a progress window with a progress bar.
        
        Args:
            parent: The parent tkinter window
            total_steps: Total number of steps expected
            title: Window title (default: "Progress")
        """
        self._cancel_event = threading.Event()
        self.total_steps = total_steps
        self.current_step = 0
        self._destroyed = False
        self._tick_job = None
        self._spinner_frames = ['⠋','⠙','⠹','⠸','⠼','⠴','⠦','⠧','⠇','⠏']
        self._spin_idx = 0
        
        self._start_time = time.perf_counter()
        
        # Create a new top-level window
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry(f"{xsize}x{ysize}")
        
        # Make it modal (optional - prevents interaction with main window)
        self.window.transient(parent)
        self.window.grab_set()
        self.window.focus_force()
        
        # Center the window
        self.window.update_idletasks()
        parent.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        x = parent_x + (parent_width // 2) - (xsize // 2)
        y = parent_y + (parent_height // 2) - (ysize // 2)
        self.window.geometry(f"{xsize}x{ysize}+{x}+{y}")
        
        # Create and pack the status label
        self.status_label = tk.Label(self.window,text="")
        self.status_label.pack(pady=6, padx=12)
        self.overlay = tk.Label(self.window,text="",anchor="center")
        self.overlay.pack(pady=6, padx=12)
        
        # Create and pack the progress bar
        self.progress_bar = ttk.Progressbar(self.window, 
            orient="horizontal", length=190, 
            mode="determinate", maximum=100)
        self.progress_bar.pack(pady=4, padx=25)
        self._schedule_tick()
        
        # Update the window to ensure it's displayed
        self.window.protocol("WM_DELETE_WINDOW", self._on_user_cancel)
        self.window.update()
    
    def step(self, status_text=None):
        """
        Increment the progress bar by one step.
        Automatically closes the window when all steps are complete.
        
        Args:
            status_text: Optional text to display above the progress bar
        """
        self.current_step += 1
        progress_percentage = (self.current_step / self.total_steps) * 100
        self.progress_bar['value'] = progress_percentage
        
        # Update status text if provided
        if status_text is not None:
            self.status_label.config(text=status_text)
        
        self.window.update()
        
        # Close the window when complete
        if self.current_step >= self.total_steps:
            self._show_completion_animation()
            
    def set_val(self, i, status_text=None):
        """
        Increment the progress bar by any abritrary value.
        Automatically closes the window when all steps are complete.
        
        Args:
            status_text: Optional text to display above the progress bar
        """
        self.current_step = i
        progress_percentage = (self.current_step / self.total_steps) * 100
        self.progress_bar['value'] = progress_percentage
        
        # Update status text if provided
        if status_text is not None:
            self.status_label.config(text=status_text)
        
        self.window.update()
        self.window.update_idletasks()
        
        # Close the window when complete
        if self.current_step >= self.total_steps:
            self._show_completion_animation()
            
    def _show_completion_animation(self,text="Finalizing...",title=None):
        """Show an animated wave effect when complete"""        
        # Switch to indeterminate mode for wave animation
        try:
            self.progress_bar.config(mode='indeterminate')
            self.progress_bar.start(10)  # Speed of animation (lower = faster)
        except:
            pass
        
        self.status_label.config(text=text)
        if title:
             self.window.title(title)
        
        elapsed = self._format_duration(time.perf_counter() - self._start_time)
        self.overlay.config(text=f"{elapsed} elapsed • finishing…")     
        
        self.window.update()
        self.progress_bar.start(10)
        
    def _on_user_cancel(self):
        """User clicked X/Cancel: mark cancelled and close."""
        self._cancel_event.set()
        try:
            self.status_label.config(text="Cancelling…")
        except Exception:
            pass
        self.close_immediately()
        
    def cancel_cb(self) -> bool:
        """Return True if user requested cancel."""
        return self._cancel_event.is_set()
    
    def _close_window(self):
        """Close the progress window"""
        self._stop_tick()
        try:
            self.progress_bar.stop()  # Stop the animation
        except:
            pass
        self._destroyed = True
        self.window.destroy()
    
    def close_immediately(self):
        """Close without animation"""
        self._stop_tick()
        self._destroyed = True
        try:
            self.progress_bar.stop()
        except Exception:
            pass
        self.window.destroy()
    
    def _schedule_tick(self):
        """Periodic UI tick to refresh elapsed/ETA + spinner."""
        if self._destroyed:
            return
        self._tick()
        # refresh ~5 times per second
        self._tick_job = self.window.after(250, self._schedule_tick)
        
    def _stop_tick(self):
        if self._tick_job is not None:
            try:
                self.window.after_cancel(self._tick_job)
            except Exception:
                pass
            self._tick_job = None
            
    def _tick(self):
        """Update spinner + elapsed/ETA text."""
        if self._destroyed:
            return

        elapsed_s = max(0.0, time.perf_counter() - self._start_time)
        # Simple ETA estimate: linear rate based on steps done so far
        if self.current_step > 0 and self.current_step < self.total_steps:
            rate = elapsed_s / self.current_step              # seconds per step
            remaining_steps = self.total_steps - self.current_step
            eta_s = remaining_steps * rate
            eta_txt = self._format_duration(eta_s)
        elif self.current_step >= self.total_steps:
            eta_txt = "0s"
        else:
            eta_txt = "—"

        spin = self._spinner_frames[self._spin_idx]
        self._spin_idx = (self._spin_idx + 1) % len(self._spinner_frames)

        elapsed_txt = self._format_duration(elapsed_s)
        # Compose overlay: spinner + percent + elapsed/ETA
        pct = (self.current_step / self.total_steps) * 100.0
        if elapsed_s > 20:
            self.overlay.config(text=f"{spin}  {pct:5.1f}%   {elapsed_txt} elapsed • ETA {eta_txt}")
        else:
            self.overlay.config(text=f"{spin}  {pct:5.1f}%   {elapsed_txt} elapsed")

    @staticmethod
    def _format_duration(seconds):
        """Human-friendly duration like 1h 02m 05s, 2m 14s, 7s."""
        seconds = int(round(seconds))
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        parts = []
        if h > 0:
            parts.append(f"{h}h")
        if m > 0 or h > 0:
            parts.append(f"{m:02d}m" if h > 0 else f"{m}m")
        if h > 0 or m > 0:
            parts.append(f"{s:02d}s" if m > 0 or h > 0 else f"{s}s")
        else:
            parts.append(f"{s}s")
        return " ".join(parts)

    

# Convenience function to use the dialog
def get_coordinates_and_projection(parent=None, title="Image Coordinates and Projection"):
    """
    Show the coordinate and projection dialog and return the results
    
    Returns:
        dict: Contains 'coordinates', 'coordinates_are_geographic', and 'projection' keys
        None: If dialog was cancelled
    """
    dialog = CoordinateProjectionDialog(parent, title)
    return dialog.result        
    
#wrapper
from functools import wraps

def clean_wms_args(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Filter out anything that is None, "None", or empty string
        clean_kwargs = {
            k: v for k, v in kwargs.items()
            if v is not None and str(v).strip() != "None" and str(v).strip() != ""
        }
        return func(*args, **clean_kwargs)
    return wrapper


class Annotations_manager:
    """
    Purpose:
        Non-modal Toplevel window for viewing, adding, and deleting special-point
        annotations (drop sondes, free-form points, polygon vertices).
        Inline fields (Type, Label, Aircraft tab, Comment) sit directly in the window.
        Clicking "New" immediately activates drag-to-place behaviour on the map —
        the annotation point appears as soon as the user moves the mouse into the map.
    Inputs:
        sp   : special_points instance (lines.sp)
        line : LineBuilder instance
    Outputs:
        Modifies sp data and triggers map redraws.
    Dependencies:
        tkinter, ttk, special_points
    Modification History:
        Written: Samuel LeBlanc, v1.69, 2026-08-24, Santa Cruz, CA
        Modified: Samuel LeBlanc, v1.69, 2026-09-01, Santa Cruz, CA
                - Moved Type/Label/Aircraft/Comment fields inline (no separate dialog).
        Modified: Samuel LeBlanc, 2026-09-25, Santa Cruz, CA
                - Default labels by type: DS01 (drop_sonde), FF01 (free_form), pg01_01 (polygon).
                - Added _on_type_change, _next_polygon_label; polygon vertex counter auto-increments.
                - _on_close now resets sp_mode/sp_pending_drag/sp_dragging so no vertex stays on mouse.
                - refresh() shows nearest/previous WP name and distance in annotation listbox.
                - New button activates immediate drag-to-place on map.
                - Auto-advance label numbering; listbox shows name/comment/type only.
                - refresh() now repopulates aircraft combobox from sp.ex_arr so newly added
                  flight paths appear without reopening the manager.
    """

    def __init__(self, sp, line):
        import tkinter as tk
        self.sp   = sp
        self.line = line
        self.root = tk.Toplevel()
        self.root.title('Annotations')
        self.root.wm_attributes('-topmost', True)
        self.line.sp_manager = self   # allow map events to call refresh()
        self.root.protocol('WM_DELETE_WINDOW', self._on_close)
        self._build()
        self.refresh()

    def _on_close(self):
        'Cancel any active annotation mode, clean up manager reference, and destroy window'
        # Reset all sp state so no vertex stays pinned to the mouse
        self.line.sp_mode         = None
        self.line.sp_pending_drag = False
        self.line.sp_dragging     = False
        try:
            self.line.line.axes.format_coord = self.line.format_position_simple
        except Exception:
            pass
        try:
            self.line.get_bg(redraw=True)
        except Exception:
            pass
        if self.line.sp_manager is self:
            self.line.sp_manager = None
        self.root.destroy()

    def _build(self):
        'Build the widget layout with inline annotation fields'
        import tkinter as tk
        from tkinter import ttk

        # --- Annotation list ---
        f_list = tk.Frame(self.root)
        f_list.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 2))
        tk.Label(f_list, text='Special Points:').pack(anchor='w')
        f_lb = tk.Frame(f_list)
        f_lb.pack(fill=tk.BOTH, expand=True)
        self.listbox = tk.Listbox(f_lb, width=50, height=10)
        scroll = tk.Scrollbar(f_lb, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scroll.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Inline fields ---
        f_fields = tk.Frame(self.root)
        f_fields.pack(fill=tk.X, padx=5, pady=(2, 2))

        tab_names = [getattr(ex, 'name', '') for ex in self.sp.ex_arr] if self.sp.ex_arr else ['']

        # Row 0: Type | Label
        tk.Label(f_fields, text='Type:').grid(row=0, column=0, sticky='w', padx=2, pady=1)
        self.type_var = tk.StringVar(value='drop_sonde')
        ttk.Combobox(f_fields, textvariable=self.type_var,
                     values=['drop_sonde', 'free_form', 'polygon'],
                     state='readonly', width=12).grid(row=0, column=1, sticky='ew', padx=2, pady=1)
        self.type_var.trace_add('write', self._on_type_change)
        tk.Label(f_fields, text='Label:').grid(row=0, column=2, sticky='w', padx=(6, 2), pady=1)
        self.label_var = tk.StringVar(value='DS01')
        tk.Entry(f_fields, textvariable=self.label_var, width=10).grid(
            row=0, column=3, sticky='ew', padx=2, pady=1)

        # Row 1: Aircraft tab | Comment
        tk.Label(f_fields, text='Aircraft:').grid(row=1, column=0, sticky='w', padx=2, pady=1)
        self.tab_var = tk.StringVar(value=tab_names[0] if tab_names else '')
        self.tab_combo = ttk.Combobox(f_fields, textvariable=self.tab_var,
                                      values=tab_names, state='readonly', width=12)
        self.tab_combo.grid(row=1, column=1, sticky='ew', padx=2, pady=1)
        tk.Label(f_fields, text='Comment:').grid(row=1, column=2, sticky='w', padx=(6, 2), pady=1)
        self.comment_var = tk.StringVar(value='')
        tk.Entry(f_fields, textvariable=self.comment_var, width=18).grid(
            row=1, column=3, sticky='ew', padx=2, pady=1)

        f_fields.columnconfigure(3, weight=1)

        # --- Buttons ---
        f_btns = tk.Frame(self.root)
        f_btns.pack(fill=tk.X, padx=5, pady=(2, 5))
        tk.Button(f_btns, text='New',             command=self._new).pack(side=tk.LEFT, padx=2)
        tk.Button(f_btns, text='Delete selected', command=self._delete).pack(side=tk.LEFT, padx=2)
        self.btn_finish_poly = tk.Button(f_btns, text='Finish polygon', command=self._finish_polygon)
        self.btn_finish_poly.pack(side=tk.LEFT, padx=2)
        tk.Button(f_btns, text='Close', command=self._on_close).pack(side=tk.RIGHT, padx=2)

    def refresh(self):
        'Rebuild the listbox and aircraft combobox — shows type, label, nearest WP info, and comment'
        import tkinter as tk
        tab_names = [getattr(ex, 'name', '') for ex in self.sp.ex_arr] if self.sp.ex_arr else ['']
        self.tab_combo['values'] = tab_names
        if self.tab_var.get() not in tab_names:
            self.tab_var.set(tab_names[0])
        self.listbox.delete(0, tk.END)
        for i in range(len(self.sp.lat)):
            sp_type = self.sp.sp_type[i]
            lbl     = self.sp.label[i]
            comment = self.sp.comments[i] if i < len(self.sp.comments) else ''
            # Show WP reference for drop_sonde, free_form, and polygon first vertex
            show_wp = (sp_type in ('drop_sonde', 'free_form') or
                       (sp_type == 'polygon' and lbl.endswith('_01')))
            wp_info = ''
            if show_wp and i < len(self.sp.nearest_wp) and self.sp.nearest_wp[i]:
                dist = float(self.sp.nearest_wp_dist[i]) if i < len(self.sp.nearest_wp_dist) else 0.0
                wp_info = '  {:.1f}km from {}'.format(dist, self.sp.nearest_wp[i])
            self.listbox.insert(
                tk.END,
                '[{}] {}{} — {}'.format(sp_type, lbl, wp_info, comment)
            )
        poly_active = getattr(self.line, 'sp_mode', None) == 'polygon'
        self.btn_finish_poly.config(state='normal' if poly_active else 'disabled')

    @staticmethod
    def _next_label(label):
        'Auto-advance a label by incrementing its trailing number (DS01 → DS02)'
        import re
        m = re.match(r'^(.*?)(\d+)$', label.strip())
        if m:
            prefix, num = m.group(1), m.group(2)
            return prefix + str(int(num) + 1).zfill(len(num))
        return label + '01'

    @staticmethod
    def _next_polygon_label(label):
        'Advance to the next polygon: pg01_03 → pg02_01'
        import re
        m = re.match(r'^(.*?)(\d+)_(\d+)$', label.strip())
        if m:
            prefix, poly_num, vtx_num = m.group(1), m.group(2), m.group(3)
            return prefix + str(int(poly_num) + 1).zfill(len(poly_num)) + '_' + '1'.zfill(len(vtx_num))
        return label

    def _on_type_change(self, *_):
        'Reset the label to the type default when the point type changes'
        defaults = {'drop_sonde': 'DS01', 'free_form': 'FF01', 'polygon': 'pg01_01'}
        t = self.type_var.get()
        lbl = self.label_var.get().strip()
        # Only auto-update when the label still carries a recognised type prefix
        if any(lbl.startswith(p) for p in ('DS', 'FF', 'pg')):
            self.label_var.set(defaults.get(t, lbl))

    def _new(self):
        'Activate immediate drag-to-place for the next annotation'
        import tkinter.messagebox as tkMessageBox
        lbl = self.label_var.get().strip()
        if not lbl:
            tkMessageBox.showerror('Error', 'Label must not be empty.', parent=self.root)
            return
        # Abort any in-progress drag so the button-release doesn't move an existing point
        self.line.sp_dragging   = False
        self.line.sp_drag_index = None
        # Push current field values to line
        self.line.sp_mode    = self.type_var.get()
        self.line.sp_label   = lbl
        self.line.sp_tab     = self.tab_var.get()
        self.line.sp_comment = self.comment_var.get()
        # Activate pending-drag: first mouse motion in map area places the point
        self.line.sp_pending_drag = True
        # Activate distance-display in status bar
        try:
            self.line.line.axes.format_coord = self.line.format_position_wp_dist
        except Exception:
            pass
        # Immediately refresh list (will show the pending entry once motion fires)
        self.refresh()
        # Auto-advance label for the next annotation (polygon vertices are handled in onrelease)
        if self.line.sp_mode != 'polygon':
            self.label_var.set(self._next_label(lbl))
        self.comment_var.set('')
        self.btn_finish_poly.config(
            state='normal' if self.line.sp_mode == 'polygon' else 'disabled'
        )
        self.line.tb.set_message(
            'Move mouse onto map to place: {} [{}]'.format(lbl, self.line.sp_mode)
        )

    def _delete(self):
        'Delete the selected annotation point'
        sel = self.listbox.curselection()
        if not sel:
            return
        i = sel[0]
        self.sp.del_point(i)
        try:
            self.line.get_bg(redraw=True)
        except Exception as e:
            print('Annotations_manager redraw error: {}'.format(e))
        self.refresh()

    def _finish_polygon(self):
        'Finish polygon drawing: discard any ghost vertex, reset state, advance label'
        # Advance UI label before delegating (sp_label still points at the ghost vertex label)
        cur = getattr(self.line, 'sp_label', self.label_var.get()).strip()
        self.line._finish_sp_polygon()
        self.label_var.set(self._next_polygon_label(cur))
