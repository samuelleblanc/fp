"""
    Purpose:
        Main program set to create a flight planning software
        Is used as a basis of the interface between an excel spreadsheet
            and a clickable map
        It is to create flight lines saved to kml, txt, xls, and others.
    Inputs: 
        test: if set to true, then command line is still useable
    Outputs:
        lines: linebuilder class object
        ui: specil ui to hold the gui interface objects
    Dependencies:
        numpy
        Tkinter
        datetime
        map_utils
        excel_interface
        map_interactive
        gui
        Basemap
        PIL (through scipy.misc.imread)
        OWSLib
    Required files:
        labels.txt: file with labels of locations
        aeronet_locations.txt: file with location of aeronet sites
        arc.ico: icon for main window
    Example:
        ...
    Modification History:   
        Written: Samuel LeBlanc, 2015-08-07, Santa Cruz, CA
                Copyright 2015 Samuel LeBlanc
        Modified: Samuel LeBlanc, 2015-09-02, NASA Ames, Santa Cruz, CA
                - added new buttons
                - changed imports to be more specific and not import everything
        Modified: Samuel LeBlanc, 2015-09-10, NASA Ames, Santa Cruz, CA
                - added multi plane capabilities via radiobuttons in the gui interface
        Modified: Samuel LeBlanc, 2015-09-16, NASA Ames
                - added icon in main figure
                - added move points buttons
                - added basemap creation questions
                - added GEOS imagerys with WMS service
        Modified: Samuel LeBlanc, 2016-07-11, on plane at SJC->WFF, CA
                - added flt_module files, rotate points, sun's principal plane direction
                - added profiles, platform information, satellite tracks
                - fixed some bugs in loading excel
        Modified: Samuel LeBlanc, 2016-07-13, WFF, VA
                - added the aeronet AOD plotting
                - added remove plots on the same buttons as add
        Modified: Samuel LeBlanc, 2016-07-17, Santa Cruz, CA
                - fixed bug that spanning past the map looses any plotting.
        Modified: Samuel LeBlanc, 2016-07-22, Santa Cruz, CA
                - added new icons for the toolbar
                - added new function calls to have the toolbar direct the refreshing
                - added showing of figures on the flt_module
                - added plotting of legend with geos wms, and cursor animation
                - fixed legend disappear issue when showing satellite tracks and aeronet values
                - updated to save kmz also, with embedded icons and altitude displayed.
                - fixed bug in bearing calculations
        Modified: Samuel LeBlanc, 2016-07-28, NASA Ames, CA
                - modified code to load special use airspace from sua.faa.gov WMS server
                - modified some potential bugs when moving lines
                - fixed bug in WMS image handling, added hires command
                - added saving excel file for pilots
        Modified: Samuel LeBlanc, 2016-08-10, NASA Ames, CA
                - modified the point selection to be a listbox instead of check marks
                - added add point dialog to put points in between others
        Modified: Samuel LeBlanc, v1.09, 2016-09-09, Swakopmund, Namibia
                - Modified code to have the user select a profile.txt file and platform.txt, and sat.tle file if not found (for fixing mac)
                - added principal plane selection button.
        Modified: Samuel LeBlanc, v1.1, 2016-09-19, Santa Cruz, CA
                - modified to have the ict file creation not override itself
                - made that kml files don't repeat
                - draggable legend
                - better update when changing window size
        Modified: Samuel LeBlanc, v1.22, 2019-06-03, Santa Cruz, CA
                - Bug fixes for line picking and climb time calculations.
        MOdified: Samuel LeBlanc, v1.23, 2019-08-05, Bathurst, NB, Canada
                - added one line saving for pilots.
        Modified: Samuel LeBlanc, v1.25, 2021-04-08, Santa Cruz, CA
                - added buttons for quick adding the IMPACTS "tropicaltidbits.com" imagery
        Modified: Samuel LeBlanc, v1.28, 2021-11-08, Santa Cruz, CA  
                - bug fix for deletion points
        Modified: Samuel LeBlanc, v1.29, 2022-01-11, Santa Cruz, CA
                - bug fix for saving multiple excel sheets
                - adding scroll to zoom 
                - adding custom color to labels.txt points
        Modified: Samuel LeBlanc, v1.30, 2022-02-03, Santa Cruz, CA
                - bug fix to for_pilots excel spreadsheet
        Modified: Samuel LeBlanc, v1.40, 2023-05-30, Santa Cruz, CA
                - added new projections
                - added new variables to the profiles.txt format
        Modified: Samuel LeBlanc, v1.41, 2023-06-08, Santa Cruz, CA
                - added surface elevation to elevation plots
                - added plotting of select kml files
                - added FIR boundaries plotting.
                - added the AERONET v3 debugging and defaults
                - modified plotting of satellite tracks for esthetics
        Modified: Samuel LeBlanc, v1.42, 2023-07-20, Santa Cruz, CA 
                - added support for the MSWMS from MSS
                - added extra selections options for the WMS loading.
        Modified: Samuel LeBlanc, v1.43, 2023-07-27, Hampton, VA 
                - bugfix for Mac OS laoding of files, and pkl map files.
        Modified: Samuel LeBlanc, v1.44, 2023-08-04, Snta Cruz, CA 
                - Adding the loading and compatibility with setuptools for pip integration and reglar python modules
        Modified: Samuel LeBlanc, v1.45, 2023-08-10, Santa Cruz, CA
                - Debugging and change of folder systems for pip install
        Modified: Samuel LeBlanc, v1.46, 2023-08-15, Santa Cruz, CA
                - Debugging for MACos and newer matplotlibs
        Modified: Samuel LeBlanc, v1.47, 2023-11-03, Santa Cruz, CA 
                - adding simple version output from command line (used for testing on conda deployments)
        Modified: Samuel LeBlanc, v1.48, 2024-02-22, Santa Cruz, CA
                - bug fix for forcing max speed, and base speed as start.
                - Added error handling during 'save all'
                - sped up interactivity and point adding
                - Added init time parsing for the MSS models in WMS.
                - upgraded plotting of figures under map for better viewing of text
                - added plot vs alt for all combined platforms and highlight of coordinated points
        Modified: Samuel LeBlanc, v1.49, 2024-04-09, Santa Cruz, CA
                - bug fix for speeds of turns and timing
                - bug fix for missing comments
                - Added file format outputs in csv for FOREFLIGHT and UFP
        Modified: Samuel LeBlanc, v1.50, 2024-04-11, Santa Cruz, CA
                - new pilot files bug fix for waypoint naming (only 5 digits) and lat/long flip
                - added file output for honeywell FMS for GIII
                - added better handling of satellite tracks defaulting to not visible for speed
                - speeded up interactions with changing labels update
                - added snapping to labeled points
                - added midpoint between 2 points
                - added waypoint name row in excel
        Modified: Samuel LeBlanc, v1.51, PItuffik, Greenland
                - automated presentation file building, 
                - waypoint naming refinment
                - file for pilot changes and updates
        Modified: Samuel LeBlanc, v1.52, Santa Cruz, CA
                - fixed flight modules bug for altitude and references
                - added update sat.tle button
                - added config folder opening
                - added flight modules for bowling alley
        Modified: Samuel LeBlanc, v1.53, Santa Cruz, CA
                - minor bug fixes, and versioning issue
        Modified: Samuel LeBlanc, v1.54, Pituffik, Greenland
                - Bug fix to table removed extra lines
                - change kml generation to be named waypoints
                - added feature to change day when loading previous file.
        Modified: Samuel LeBlanc, v1.55, Pituffik, Greenland + Santa Cruz, CA
                - Added fix to coloring of the for_pilots file, and formatting. 
                - added an ER2 specific file format.
                - Added longer timeout for mss profile
                - Added ability to add magnetic heading indicator to pilot formats, with magnetic declination in profiles.txt
        Modified: Samuel LeBlanc, v1.56, NASA Langley Research Center, Virginia
                - Added 2 bespoke NURTURE flight modules.                                                                                                 
                - Added modifications to zeroth longitude of the North Polar Stereo.
                - Slight modifications to turn bank angles for G3.
                - setup files for NURTURE 2026.
        Modified: Samuel LeBlanc, v1.60, 2025-10-01 (first day of a government shutdown) Santa Cruz, CA
                - bug fix for plotting in multiple different projections, while keeping the great circle lines.
                - New feature - North Atlantic and Pacific-Oceanic routes, based on flightplandb API.
                - New feature - modified the image_corners.json file format to handle different types of projections from input images.
                - Bug fixes to MSS Profile init time checking.
                - Added projection handling in MSS models.
                - Updated the labels.txt for arctic locations that may be important to NURTURE.
                - Added an initial try at a parameterized NASA 777 flight characteristics.
                - Changed defaults of NURTURE projection to lamber azimuthal equal area.
        Modified: Samuel LeBlanc, v1.61, 2025-10-07, Santa Cruz, CA
                - Modifying the build environment for ensuring deployment to mac os, via conda
                - Add the simplying read of mss.txt to skip interface if only one url is present.
        Modified: Samuel LeBlanc, v1.62, 2025-10-20, Santa Cruz, CA
                - Adding manual headwind inputs and calculations
                - Adding explicit turn type and turn time descriptions.
                - Improved turn time calculations for the different turn types
                - Adding new excel columns to habndle the headwind, turn types, and potential for time points.
                - Added sat.json for handling the geostationary satellite types
                - Adding multiple new satellites descriptions.
                - Added Canadian restricted airspace plotting
                - Added the headwind calculations from GFS downloads.
        Modified: Samuel LeBlanc, v1.63, 2025-11-19, Santa Cruz, CA
                - Bug fix on tropical tidbits loading
                - Bug fix on add points
                - Changed units for nautical miles from [nm] to [Nmi]
                - Turn time for overlfly and 90-270 refined (reduced)
                - added automated docx creation
                - modified the for piltos excel writer to use xlswriter (offline) instead of xlwings, to prevent mix-ups
                - Adding the coast buffer indencation
                - Fixed satellite tracks disapearing, and interplay with zoom button
                - Added measurement tool
                - Added help button
        Modified: Samuel LeBlanc, v1.64, 2026-01-27, Santa Cruz, CA
                - cleaning up the point styles for kml - for better plotting on MTS.
                - bug fix on cancel button for MSS
                - fixing up to ensure last point is on the ground.
                - bug fix to missing alt value when saving for pilot excel
                - added function to flip order of a set number of points
                - fixed problem with turn types and wrong amount of delay
        Modified: Samuel LeBlanc, v1.65, 2026-05-18, Santa Cruz, CA
                - Update loading of headwinds using grib instead of the dddirect nomads
                - update the TLE for update sat.tle from celestrak
                - fix for SUA, becuase website has updated.
        Modified: Samuel LeBlanc, v1.66, 2026-05-21, Santa Cruz, CA
                - fixed turn time issue not updating.
                - fixed some problematic WMS links
        Modified: Samuel LeBlanc, v1.67, 2026-06-02, Santa Cruz, CA
                - Added GV flight parameterization based on ACCLIP
                - Added 777 flight parameterization based on first transit flight to Langley
                - Added configuration butten for the flight track.
        Modified: Samuel LeBlanc, v1.68, 2026-08-11, Santa Cruz, CA
                - Use certifi SSL certificates in build_basemap to fix Windows certificate store errors on download of natural earth features.
        Modified: Samuel LeBlanc, v1.69, 2026-08-24, Santa Cruz, CA
                - Added special_points (specialpoints.py) initialization in Create_interaction().
                - Added Annotations button in build_buttons() for map-click annotation entry.
        Modified: Samuel LeBlanc, 2026-09-25, Santa Cruz, CA
                - Pass lines.ex_arr (not a new [wb] list) to special_points so sp.ex_arr stays in
                  sync when new aircraft are added.
        Modified: Samuel LeBlanc, 2026-12-15, Santa Cruz, CA
                - Added 'Remove day/night' toggle button at row=3 (between Coast buffer and NATS);
                  all subsequent sidebar rows shifted down by one.

"""
try:
    import Tkinter as tk
except:
    import tkinter as tk
    import tkinter as Tkinter
from tkinter import ttk
try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2TkAgg
except:
    #from matplotlib.backends.backend_tkagg import FigureCanvasTk as FigureCanvasTkAgg
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk as NavigationToolbar2TkAgg
from matplotlib.figure import Figure
#import numpy as np
#from mpl_toolkits.basemap import Basemap
import datetime
import dateutil
#import scipy, scipy.misc, scipy.special, scipy.integrate
try:
    import Tkinter, FixTk, PIL
except: 
    import PIL
import re #, copy
#import ephem

try:
    import urllib2, socket, _socket, _ssl, _elementtree
except:
    import urllib, socket, _socket, _ssl, _elementtree
import pykml, simplekml
import gpxpy, gpxpy.gpx

try:
    import map_utils as mu
    import excel_interface as ex
    import map_interactive as mi
    import gui
    import aeronet
except ModuleNotFoundError:
    from . import map_utils as mu
    from . import excel_interface as ex
    from . import map_interactive as mi
    from . import gui
    from . import aeronet

try:
    import tkSimpleDialog, tkFileDialog, tkMessageBox
except:
    import tkinter.simpledialog as tkSimpleDialog
    import tkinter.filedialog as tkFileDialog
    import tkinter.messagebox as tkMessageBox
#import owslib, owslib.wms, owslib.util
#from xlwings import Range, Sheet, Workbook
#import win32com, win32com.client
#import FileDialog
#import six, six.moves
import warnings

try:
    from version import __version__
except ModuleNotFoundError:
    from .version import __version__

import argparse

profile_filename = 'profiles.txt'
platform_filename = 'platform.txt'
icon_filename = 'arc.ico'

def Get_basemap_profile():
    'Program to load profile dict basemap values'
    defaults = Get_default_profile(profile_filename)
    select = gui.Select_profile(defaults)
    return select.profile

def read_prof_file(filename):
    """
    Program that reads a file with dict format and interprets it for use within the variable space here
    """
    profile = []
    f = open(filename,'r')
    dd = None
    for line in f:
        if line.strip().startswith('#'):
            continue
        if not dd:
            first = True
            dd = line
        else:
            first = False
        if ('{' in dd) & ('}' in dd):
            profile.append(eval(dd.strip()))
            dd = line.strip()
        else:
            if first: 
                dd = line.strip()
            else:
                dd = ''.join((dd.strip(),line.strip()))
    if len(dd)>0:
        profile.append(eval(dd.strip()))
    return profile
    
def Get_default_profile(filename):
    """
    Program to try and read a text file with the default profiles
    If unavailable use some hardcoded defaults
    """
    try:
        profile = read_prof_file(filename)
    except Exception as e:
        print('**Error reading profiles file, using defaults ',e)
        profile = [{'Profile':'ORACLES','Campaign':'ORACLES','Plane_name':'P3',
                     'Start_lon':'14 38.717E','Start_lat':'22 58.783S',
                     'Lon_range':[-20,20],'Lat_range':[-30,10],
                     'UTC_start':7.0,'UTC_conversion':+2.0,
                     'start_alt':95.0,'proj':'PlateCarree'},
                    {'Profile':'NAAMES','Campaign':'NAAMES','Plane_name':'C130',
                     'Start_lon':'52 44.547W','Start_lat':'47 37.273N',
                     'Lon_range':[-55,-20],'Lat_range':[40,60],
                     'UTC_start':8.5,'UTC_conversion':-2.5,
                     'start_alt':110.0},
                    {'Profile':'KORUS-AQ','Campaign':'KORUS-AQ','Plane_name':'DC8',
                     'Start_lon':'126 47.663E','Start_lat':'37 33.489N',
                     'Lon_range':[120,135],'Lat_range':[20,40],
                     'UTC_start':8.5,'UTC_conversion':+9,
                     'start_alt':20.0},
                    {'Profile':'AJAX','Campaign':'AJAX','Plane_name':'Alpha-jet',
                     'Start_lon':'122 3.489W','Start_lat':'37 24.387N',
                     'Lon_range':[-125,-115],'Lat_range':[30,40],
                     'UTC_start':20.0,'UTC_conversion':+7,
                     'start_alt':95.0}]
    return profile

def open_help_pdf():
    import os
    import sys
    import webbrowser
    pdf_path = os.path.abspath("MovingLines_QuickGuide.pdf")   # adjust path as needed
    try:
        webbrowser.open_new(pdf_path)
    except:
        print('Problem with loading pdf')


class window:
    def __init__(self, root):
        self.root = root
        self.root.wm_title('Moving Lines: Flight planning '+__version__)
        self.root.geometry('900x950')
        self.w = 900
        self.fig = Figure()
        #self.ax1 = self.fig.add_subplot(111)
        try:
            self.root.tk.call('wm','iconbitmap',ui.root._w,'-default',icon_filename)
        except:
            pass
        self.create_left_buttons()
        self.create_right_graph()    

    def create_right_graph(self):
        right_frame = ttk.Frame(self.root)
        right_frame.pack(side=tk.RIGHT,fill=tk.BOTH,expand=True)
        self.canvas = FigureCanvasTkAgg(self.fig,right_frame) 
        self.canvas.get_tk_widget().pack(in_=right_frame,side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        self.canvas.draw()
        #self.tb = NavigationToolbar2TkAgg(self.canvas,right_frame)
        self.tb = gui.toolbar_with_measure(self.canvas,right_frame)
        self.tb.pack(in_=right_frame,side=tk.BOTTOM)
        self.tb.update()
        self.canvas._tkcanvas.pack(in_=right_frame,side=tk.TOP,fill=tk.BOTH, expand=1)

    def create_left_buttons(self):
        left_frame = ttk.Frame(self.root)
        left_frame.pack(side=tk.LEFT,expand=False)
        side = tk.TOP
        h = 2
        w = 20
        self.progressbar = ttk.Progressbar()
        self.progressbar.pack(in_=left_frame,side=tk.BOTTOM)
        footer = ttk.Frame(left_frame)
        footer.pack(side=tk.BOTTOM, anchor='w')
        base_font = tk.font.nametofont("TkDefaultFont")
        link_font = base_font.copy()
        link_font.configure(underline=True)
        label = ttk.Label(footer,text='by Samuel LeBlanc\n NASA Ames',font=base_font)
        label.pack(side=tk.LEFT) #in_=left_frame,side=tk.BOTTOM)
        help_label = ttk.Label(footer,text='Help',foreground='blue',cursor='hand2',font=link_font)
        help_label.pack(side=tk.LEFT)#in_=left_frame,side=tk.BOTTOM)
        help_label.bind("<Button-1>", lambda e: open_help_pdf())
        def on_enter(e):
            help_label.configure(font=link_font)

        def on_leave(e):
            help_label.configure(font=base_font)

        help_label.bind("<Enter>", on_enter)
        help_label.bind("<Leave>", on_leave)
        
        self.left_frame = left_frame
        self.top = left_frame


def Create_gui(vertical=True):
    'Program to set up gui interaction with figure embedded'
    class ui:
        pass
    ui = ui
    ui.root = tk.Tk()
    ui.root.wm_title('Moving Lines: Flight planning '+__version__)
    ui.root.geometry('900x950')
    ui.w = 900
    try:
        ui.root.tk.call('wm','iconbitmap',ui.root._w,'-default',icon_filename)
    except:
        pass
    ui.top = tk.Frame(ui.root)
    ui.bot = tk.Frame(ui.root)
    if vertical:
        ui.top.pack(side=tk.LEFT,expand=False)
        ui.bot.pack(side=tk.RIGHT,fill=tk.BOTH,expand=True)
    else:
        ui.top.pack(side=tk.TOP,expand=False)
        ui.bot.pack(side=tk.BOTTOM,fill=tk.BOTH,expand=True)
    ui.fig = Figure()
    ui.ax1 = ui.fig.add_subplot(111)
    ui.canvas = FigureCanvasTkAgg(ui.fig,master=ui.bot)
    try:
        ui.canvas.show()
    except:
        ui.canvas.draw()
    ui.canvas.get_tk_widget().pack(in_=ui.bot,side=tk.BOTTOM,fill=tk.BOTH,expand=1)
    ui.tb = gui.custom_toolbar(ui.canvas,ui.root)
    print('.. loaded the gui custom toolbar')
    ui.tb.pack(in_=ui.bot,side=tk.BOTTOM)
    ui.tb.update()
    ui.canvas._tkcanvas.pack(in_=ui.bot,side=tk.TOP,fill=tk.BOTH,expand=1)
    return ui
    
class VerticalScrolledFrame(ttk.Frame):
    def __init__(self, parent, *args, **kw):
        ttk.Frame.__init__(self, parent, *args, **kw)

        # Create a canvas object and a vertical scrollbar for scrolling it.
        vscrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL)
        vscrollbar.pack(fill=tk.Y, side=tk.RIGHT, expand=tk.FALSE)
        self.canvas = tk.Canvas(self, bd=0, highlightthickness=0, 
                                width = 200, height = 400,
                                yscrollcommand=vscrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.TRUE)
        vscrollbar.config(command = self.canvas.yview)

        # Reset the view
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)

        # Create a frame inside the canvas which will be scrolled with it.
        self.interior = ttk.Frame(self.canvas)
        self.interior.bind('<Configure>', self._configure_interior)
        self.canvas.bind('<Configure>', self._configure_canvas)
        self.interior_id = self.canvas.create_window(0, 0, window=self.interior, anchor=tk.NW)


    def _configure_interior(self, event):
        # Update the scrollbars to match the size of the inner frame.
        size = (self.interior.winfo_reqwidth(), self.interior.winfo_reqheight())
        self.canvas.config(scrollregion=(0, 0, size[0], size[1]))
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            # Update the canvas's width to fit the inner frame.
            self.canvas.config(width = self.interior.winfo_reqwidth())
        
    def _configure_canvas(self, event):
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            # Update the inner frame's width to fill the canvas.
            self.canvas.itemconfigure(self.interior_id, width=self.canvas.winfo_width())
        

def build_buttons(ui,lines,vertical=True):
    'Program to set up the buttons'
    try:
        import gui
    except ModuleNotFoundError:
        from . import gui
    import tkinter as tk
    from matplotlib.colors import cnames

    if vertical:
        side = tk.TOP
        h = 2
        w = 20
    else:
        side = tk.LEFT
        h = 20
        w = 2
    g = gui.gui(lines,root=ui.root,noplt=True)
    g.refresh_style = ttk.Style()
    g.refresh_style.configure('B1.TButton',background='chartreuse',foreground='green')
    g.refresh = ttk.Button(g.root,text='Refresh',
                          command=g.refresh,style='B1.TButton')
    g.refreshspeed = ttk.Button(g.root,text='Refresh without Speeds',
                          command=g.refresh_nospeed)
    g.bopenfile = ttk.Button(g.root,text='Open',
                            command=g.gui_open_xl)
    g.bsavexl = ttk.Button(g.root,text='Save',
                          command=g.gui_save_xl)
    g.bsavexl_pilot = ttk.Button(g.root,text='for pilot',
                          command=g.gui_save_xl_pilot)
    g.bsavetxt = ttk.Button(g.root,text='TXT',
                          command=g.gui_save_txt)
    g.bsaveas2kml = ttk.Button(g.root,text='SaveAs',
                              command=g.gui_saveas2kml)
    g.bsave2kml = ttk.Button(g.root,text='Update',
                            command=g.gui_save2kml)
    g.bsave2gpx = ttk.Button(g.root,text='GPX',
                            command=g.gui_save2gpx)
    g.bsave2ict = ttk.Button(g.root,text='ICT',
			    command=g.gui_save2ict)
    g.bsavepng = ttk.Button(g.root,text='map to PNG',
			    command=g.gui_savefig)       
    g.bsaveall_style = ttk.Style()
    g.bsaveall_style.configure('B2.TButton',background='lightskyblue',foreground='blue')
    g.bsaveall = ttk.Button(g.root,text='Save All',
			    command=g.gui_saveall,style='B2.TButton')
    g.bsavepptx = ttk.Button(g.root,text='pptx',
                             command=g.gui_savepptx)
    g.bsavedocx = ttk.Button(g.root,text='docx',
                             command=g.gui_savedocx)                         
    g.refresh.pack(in_=ui.top,side=side,fill=tk.X,pady=0)
    g.refreshspeed.pack(in_=ui.top,side=side,fill=tk.X,pady=0)
    ttk.Label(g.root,text='File options').pack(in_=ui.top,side=side) 
    g.frame_xl = ttk.Frame(ui.top)
    g.frame_xl.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    ttk.Label(ui.top,text='Excel file:').pack(in_=g.frame_xl,side=tk.LEFT)
    g.bopenfile.pack(in_=g.frame_xl,side=tk.LEFT)
    g.bsavexl.pack(in_=g.frame_xl,side=tk.LEFT)
    g.bsavexl_pilot.pack(in_=g.frame_xl,side=tk.LEFT)
    g.frame_kml = tk.Frame(ui.top)
    g.frame_kml.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    tk.Label(ui.top,text='Kml file:').pack(in_=g.frame_kml,side=tk.LEFT)
    g.bsaveas2kml.pack(in_=g.frame_kml,side=tk.LEFT)
    g.bsave2kml.pack(in_=g.frame_kml,side=tk.LEFT)
    g.frame_save = ttk.Frame(ui.top)
    g.frame_save.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    ttk.Label(ui.top,text='Saving to:').pack(in_=g.frame_save,side=tk.LEFT)
    g.bsavetxt.pack(in_=g.frame_save,side=tk.RIGHT)
    g.bsave2gpx.pack(in_=g.frame_save,side=tk.RIGHT)
    g.bsave2ict.pack(in_=g.frame_save,side=tk.RIGHT)
    g.frame_save2 = ttk.Frame(ui.top)
    g.frame_save2.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    g.bsavepng.pack(in_=ui.top,side=side) #g.frame_save2,side=tk.RIGHT)
    g.bsaveall.pack(in_=g.frame_save2,side=tk.LEFT)
    ttk.Label(ui.top,text='Save:').pack(in_=g.frame_save2,side=tk.LEFT)
    g.bsavepptx.pack(in_=g.frame_save2,side=tk.LEFT) 
    g.bsavedocx.pack(in_=g.frame_save2,side=tk.LEFT)     
    tk.Frame(g.root,height=h,width=w,bg='black',relief='sunken'
             ).pack(in_=ui.top,side=side,padx=8,pady=5)
    g.frame_plot = ttk.Frame(ui.top)
    g.frame_plot.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    ttk.Label(ui.top,text='Plots:').pack(in_=g.frame_plot,side=tk.LEFT)
    g.bplotlat = ttk.Button(g.root,text='Alt vs Lat',
                           command=g.gui_plotaltlat)
    g.bplotlat.pack(in_=g.frame_plot,side=tk.RIGHT)
    g.bplotalt = ttk.Button(g.root,text='Alt vs time',
                           command=g.gui_plotalttime)
    g.bplotalt.pack(in_=g.frame_plot,side=tk.RIGHT)
    g.bplotsza = ttk.Button(g.root,text='SZA',
                           command=g.gui_plotsza)
    g.bplotsza.pack(in_=g.frame_plot,side=tk.RIGHT)
    g.frame_plot2 = ttk.Frame(ui.top)
    g.frame_plot2.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    g.bplotaltmss = ttk.Button(g.root,text='MSS Profile',
                           command=g.gui_plotmss_profile)
    g.bplotaltmss.pack(in_=g.frame_plot2,side=tk.RIGHT)
    g.bplotaltcombined = ttk.Button(g.root,text='Combined Alt vs time',
                           command=g.gui_plotalttime_cmb)
    g.bplotaltcombined.pack(in_=g.frame_plot2,side=tk.RIGHT)
    tk.Frame(g.root,height=h,width=w,bg='black',relief='sunken'
             ).pack(in_=ui.top,side=side,padx=8,pady=5)
    g.frame_select = tk.Frame(g.root,relief=tk.SUNKEN,bg='white')
    g.frame_select.pack(in_=ui.top,side=side,fill=tk.BOTH)
    tk.Label(g.root,text='Flight paths:',bg='white').pack(in_=g.frame_select,side=side)
    g.newflight_off = False
    g.flightselect_arr = []
    g.flightconfig_arr = []
    g.flightlabel_arr = []
    g._make_flight_row(0, lines.ex.name, lines.ex.color)
    g.flightselect_arr[0].select()
    g.iactive.set(0)
    if getattr(lines.ex, '_needs_config', False):
        g.root.after(200, lambda: g.gui_flightconfig(0))
    g.newflightpath = ttk.Button(g.root,text='New flight path',
                                command = g.gui_newflight)
    g.newflightpath.pack(in_=ui.top,padx=5,pady=2)
    #g.removeflightpath = tk.Button(g.root,text='Remove flight path',
    #                               command = g.gui_removeflight)
    #g.removeflightpath.pack(in_=ui.top,padx=5,pady=5)
    style = ttk.Style()
    base = 'TButton'
    tight = 'Tight.TButton'
    style.layout(tight, style.layout(base))    
    style.configure(tight, padding=(0, 0))
    bg = style.lookup("TFrame", "background")
    fg = style.lookup("TLabel", "foreground")
    tk_rgb_to_hex = lambda rgb:"#%02x%02x%02x" % tuple(v // 256 for v in rgb)
    hex_to_rgb8 = lambda h: tuple(int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    
    def blend(hex1, hex2, t=0.25):
        r1, g1, b1 = hex_to_rgb8(hex1)
        r2, g2, b2 = hex_to_rgb8(hex2)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b:02x}"
        
    accent_border = tk_rgb_to_hex(g.root.winfo_rgb("SystemHighlight"))
    if not accent_border:
        accent_border = bg
    hover_bg = blend('#fdfdfd', accent_border, t=0.18)
    try:
        bg_rgb = g.root.winfo_rgb(bg)
        luma = (0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2]) / 65535
        is_dark = luma < 0.5
    except Exception:
        is_dark = False
    btn_bg = blend(bg, '#ffffff', t=0.12) if is_dark else bg
    btn_fg = '#ffffff' if is_dark else '#111111'
    btn_hover_bg = blend(bg, '#ffffff', t=0.28) if is_dark else hover_bg

    #style.layout(tight,[('Button.border', {'children': [('Button.focus', {'children': [('Button.padding', {'padding': (1, 0), 'children': [('Button.label', {'sticky': 'nswe'})], 'sticky': 'nswe'})], 'sticky': 'nswe'})], 'sticky': 'nswe'})])
    tk.Frame(g.root,height=h,width=w,bg='black',relief='sunken'
             ).pack(in_=ui.top,side=side,padx=3,pady=5)
    g.frame_points = ttk.Frame(ui.top)
    g.frame_points.pack(in_=ui.top,side=side,fill=tk.X,pady=2)
    ttk.Label(ui.top,text='Points:').pack(in_=g.frame_points,side=tk.LEFT)
    specs = [
        ("addpoint",  "Add",    g.gui_addpoint),
        ("movepoints","Move",   g.gui_movepoints),
        ("rotpoints", "Rotate", g.gui_rotatepoints),
        ("flippoints","Flip",   g.gui_fliporder),
    ]

    for attr, text, cmd in specs:
        btn = tk.Button(g.frame_points, text=text, command=cmd, padx=4, pady=0,
                        borderwidth=1, highlightthickness=0,
                        bg=btn_bg, fg=btn_fg,
                        activebackground=btn_hover_bg, activeforeground=btn_fg)
        btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=btn_hover_bg,
                        highlightbackground=accent_border, highlightcolor=accent_border))
        btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=btn_bg,
                        highlightbackground=accent_border, highlightcolor=accent_border))
        btn.pack(side=tk.LEFT, padx=0, pady=0)
        setattr(g, attr, btn)
    
    #g.addpoint = ttk.Button(g.frame_points,text='Add',style=tight,
    #                        command = g.gui_addpoint)
    #g.addpoint.pack(in_=g.frame_points,padx=0,pady=0,side=tk.LEFT)
    #g.movepoints = ttk.Button(g.frame_points,text='Move',style=tight,
    #                         command = g.gui_movepoints)
    #g.movepoints.pack(in_=g.frame_points,padx=0,pady=0,side=tk.LEFT)
    #g.rotpoints = ttk.Button(g.frame_points,text='Rotate',style=tight,
    #                         command = g.gui_rotatepoints)
    #g.rotpoints.pack(in_=g.frame_points,padx=0,pady=0,side=tk.LEFT)
    #g.flippoints = ttk.Button(g.frame_points,text='Flip',style=tight,
    #                         command = g.gui_fliporder)
    #g.flippoints.pack(in_=g.frame_points,padx=0,pady=0,side=tk.LEFT)
    g.frame_mods = ttk.Frame(ui.top)
    g.frame_mods.pack(in_=ui.top,side=side,fill=tk.X,pady=2,padx=10,expand=True)
    g.add_flt_module = ttk.Button(g.root,text='Add flt module', command=g.gui_flt_module)
    #g.add_flt_module.pack(in_=g.frame_mods,pady=2,side=tk.RIGTH)
    g.bannotations = tk.Button(g.root, text='Annotations', command=g.gui_annotations,
                               padx=4, pady=2, borderwidth=1, highlightthickness=0,
                               bg=btn_bg, fg=btn_fg,
                               activebackground=btn_hover_bg, activeforeground=btn_fg)
    g.bannotations.bind("<Enter>", lambda e, b=g.bannotations: b.configure(bg=btn_hover_bg))
    g.bannotations.bind("<Leave>", lambda e, b=g.bannotations: b.configure(bg=btn_bg))
    g.add_flt_module.pack(in_=g.frame_mods,pady=2,padx=10,side="left")
    g.bannotations.pack(in_=g.frame_mods,pady=2,padx=10,side="left")
    tk.Frame(g.root,height=h,width=w,bg='black',relief='sunken'
             ).pack(in_=ui.top,side=side,padx=8,pady=5)
    side_bar = g.root
    side_bar2 = VerticalScrolledFrame(side_bar)
    side_bar2.pack(in_=ui.top,expand = True, fill = tk.BOTH)
    top_gui = side_bar2.interior
    #top_gui = ui.top
    #tk.Label(g.root,text='Extra info:').pack(in_=ui.top,side=side)
    
    g.baddsat = ttk.Button(side_bar,text='Satellite tracks',
                         command = g.dummy_func)
    #g.baddsat.pack(in_=top_gui)
    g.baddsat.grid(in_=top_gui,row=0,column=0,  sticky='w'+'e'+'n'+'s')
    g.baddsat.config(command=g.gui_addsat_tle)
    g.baddaeronet = ttk.Button(side_bar,text='current\nAERONET AOD',
                         command = g.dummy_func)
    #g.baddaeronet.pack(in_=top_gui)
    g.baddaeronet.grid(in_=top_gui,row=0,  column=1,  sticky='w'+'e'+'n'+'s')
    g.baddaeronet.config(command=g.gui_addaeronet)
    
    g.baddsua = ttk.Button(side_bar,text='Special Use Airspace\n[USA]',
                         command = g.gui_add_SUA_WMS)
    g.baddsua.grid(in_=top_gui,row=1,column=0,  sticky='w'+'e'+'n'+'s')
    g.baddcanair = ttk.Button(side_bar,text='Restricted Airspace\n[CAN]',
                         command = g.gui_add_CAN_Air)
    g.baddcanair.grid(in_=top_gui,row=1,column=1,  sticky='w'+'e'+'n'+'s')
    g.baddcoast = ttk.Button(side_bar,text='Coast buffer',
			    command=g.gui_addcoast) 
    g.baddcoast.grid(in_=top_gui,padx=0,pady=0,row=2,column=0,  sticky='w'+'e'+'n'+'s')
    g.baddfir = ttk.Button(side_bar,text='FIR boundaries',
                         command = g.gui_add_FIR)
    #g.baddfir.pack(in_=g.frame_airspace,padx=0,pady=0,side=tk.LEFT,anchor=tk.CENTER)
    g.baddfir.grid(in_=top_gui,padx=0,pady=0,row=2,column=1,  sticky='w'+'e'+'n'+'s')
    
    g.btoggle_nightshade = ttk.Button(side_bar,text='Remove day/night',
                         command = g.gui_toggle_nightshade)
    g.btoggle_nightshade.grid(in_=top_gui,padx=0,pady=0,row=3,column=0,columnspan=2,sticky='w'+'e'+'n'+'s')

    g.baddnats = ttk.Button(side_bar,text='North Atlantic routes',
                         command = g.gui_add_NATS)
    g.baddnats.grid(in_=top_gui,row=4,column=0,  sticky='w'+'e'+'n'+'s')
    g.baddpocats = ttk.Button(side_bar,text='Pacific-Oceanic routes',
                         command = g.gui_add_POCATS)
    g.baddpocats.grid(in_=top_gui,padx=0,pady=0,row=4,column=1,  sticky='w'+'e'+'n'+'s')

    #g.frame_wms = ttk.Frame(top_gui)
    #g.frame_wms.pack(in_=top_gui,side=side,fill=tk.X,pady=2)
    g.baddwms = ttk.Button(side_bar,text='WMS layer',
                         command = g.gui_add_any_WMS)
    #g.baddwms.pack(in_=g.frame_wms,side=tk.LEFT,anchor=tk.CENTER)
    g.baddwms.grid(in_=top_gui,padx=0,pady=0,row=5,column=0,  sticky='w'+'e'+'n'+'s')
    g.baddkml = ttk.Button(side_bar,text='KML/KMZ',
                         command = g.gui_add_kml)
    #g.baddkml.pack(in_=g.frame_wms,padx=0,pady=0,side=tk.LEFT,anchor=tk.CENTER)
    g.baddkml.grid(in_=top_gui,padx=0,pady=0,row=5,column=1,  sticky='w'+'e'+'n'+'s')

    g.baddmss = ttk.Button(side_bar,text='MSS models',
                         command = g.gui_add_MSS)
    g.baddmss.grid(in_=top_gui,padx=0,pady=0,row=6,column=0,columnspan=2,sticky='w'+'e'+'n'+'s')
    #tk.Frame(side_bar,height=h,width=w,bg='black',relief='sunken'
    #         ).pack(in_=top_gui,side=side,padx=8,pady=5)
    tk.Frame(side_bar,height=h,width=w,bg='black',relief='sunken'
             ).grid(in_=top_gui,padx=8,pady=5,row=7,column=0,columnspan=2,sticky=tk.W+tk.E)

    g.bupsat = ttk.Button(side_bar,text='Update sat.tle',
                         command = g.dummy_func)
    #g.baddsat.pack(in_=top_gui)
    g.bupsat.grid(in_=top_gui,row=8,column=0,  sticky='w'+'e'+'n'+'s')
    g.bupsat.config(command=g.gui_update_tle)
    g.bconfig_folder = ttk.Button(side_bar,text='Open config\nfolder',
                         command = g.dummy_func)
    #g.baddaeronet.pack(in_=top_gui)
    g.bconfig_folder.grid(in_=top_gui,row=8,  column=1,  sticky='w'+'e'+'n'+'s')
    g.bconfig_folder.config(command=g.gui_openconfig)

    g.bheadwind = ttk.Button(side_bar,text='Calculate Headwinds',
                         command = g.dummy_func)
    g.bheadwind.grid(in_=top_gui,padx=0,pady=0,row=9,column=0,columnspan=2,sticky='w'+'e'+'n'+'s')
    g.bheadwind.config(command=g.gui_get_headwind)

    tk.Frame(side_bar,height=h,width=w,bg='black',relief='sunken'
             ).grid(in_=top_gui,padx=8,pady=5,row=10,column=0,columnspan=2,sticky=tk.W+tk.E)
    #ttk.Label(side_bar,text='from local images:').pack(in_=top_gui,side=tk.BOTTOM)
    #g.frame_boc = ttk.Frame(top_gui)
    #g.frame_boc.pack(in_=top_gui,side=side,fill=tk.X,pady=2)
    g.baddbocachica = ttk.Button(side_bar,text='Forecast\nfrom Bocachica',
                         command = g.gui_addbocachica)
    #g.baddbocachica.pack(in_=g.frame_boc,padx=0,pady=0,side=tk.LEFT,anchor=tk.CENTER)
    g.baddbocachica.grid(in_=top_gui,padx=0,pady=0,row=11,column=0,  sticky='w'+'e'+'n'+'s')
    g.baddtrajectory = ttk.Button(side_bar,text='trajectory\nImage',
                         command = g.gui_addtrajectory)
    #g.baddtrajectory.pack(in_=g.frame_boc,padx=0,pady=0,side=tk.LEFT,anchor=tk.CENTER)
    g.baddtrajectory.grid(in_=top_gui,padx=0,pady=0,row=11,column=1,  sticky='w'+'e'+'n'+'s')
    g.baddfigure = ttk.Button(side_bar,text='image',
                         command = g.gui_addfigure)
    #g.baddfigure.pack(in_=top_gui)
    g.baddfigure.grid(in_=top_gui,padx=0,pady=0,row=12,column=0,columnspan=2,  sticky='w'+'e'+'n'+'s')
    g.figure_buttons_frame = ttk.Frame(side_bar)
    g.figure_buttons_frame.grid(in_=top_gui,padx=0,pady=0,row=13,column=0,columnspan=2,  sticky='w'+'e'+'n'+'s')
    g.baddtidbit = ttk.Button(side_bar,text='Tropical tidbit',
                         command = g.gui_addtidbit)
    #g.baddtidbit.pack(in_=top_gui)
    g.baddtidbit.grid(in_=top_gui,padx=0,pady=0,row=14,column=0,columnspan=2,  sticky='w'+'e'+'n'+'s')

    tk.Frame(side_bar,height=h,width=w,bg='black',relief='sunken'
             ).grid(in_=top_gui,padx=8,pady=5,row=15,column=0,columnspan=2,sticky=tk.W+tk.E)
    quit_style = ttk.Style()
    quit_style.configure('B3.TButton',background='lightcoral',foreground='darkred')
    ttk.Button(side_bar,text='Quit',command=g.stopandquit,style='B3.TButton'
              ).grid(in_=top_gui,padx=8,pady=5,row=16,column=0,columnspan=2,sticky=tk.W+tk.E)
    g.active_style = ttk.Style()
    g.active_style.configure('Ba.TButton',background='grey',foreground='black')
    g.pressed_style = ttk.Style()
    g.pressed_style.configure('Bp.TButton',background='darkgrey',foreground='darkgrey')
    g.bg = 'Ba.TButton'#g.baddsat.cget('bg')
    ui.g = g

def get_datestr(ui):
    import tkinter.simpledialog as tkSimpleDialog
    from datetime import datetime
    import re
    ui.datestr = tkSimpleDialog.askstring('Flight Date','Flight Date (yyyy-mm-dd):',initialvalue=datetime.utcnow().strftime('%Y-%m-%d'))
    if not ui.datestr:
        ui.datestr = datetime.utcnow().strftime('%Y-%m-%d')
    else:
        while not re.match('[0-9]{4}-[0-9]{2}-[0-9]{2}',ui.datestr):
            ui.datestr = tkSimpleDialog.askstring('Flight Date',
                                                  'Bad format, please retry!\nFlight Date (yyyy-mm-dd):')
            if not ui.datestr:
                ui.datestr = datetime.utcnow().strftime('%Y-%m-%d')
    ui.ax1.set_title(ui.datestr)

def savetmp(ui,wb):
    import tempfile, os,sys
    if sys.platform == "darwin":
        # OS X
        tmpfilename = os.path.expanduser(os.path.join('~/Library/Containers/com.microsoft.Excel/Data',ui.datestr+'.xlsx'))
    else:
        # Windows...
        tmpfilename = os.path.join(tempfile.gettempdir(),ui.datestr+'.xlsx')
    
    if os.path.isfile(tmpfilename):
        import random,string
        tmpfilename = tmpfilename[0:-5]+'_tmp'+''.join(random.choices(string.ascii_uppercase + string.digits, k=4))+'.xlsx'
    try:
        wb.save2xl(tmpfilename)
    except:
        print('unable to save excel to temp file:'+tmpfilename)
        print('continuing ...')

def init_plot(m,start_lon='14 38.717E',start_lat='22 58.783S',color='red'):
    lat0,lon0 = mi.pll(start_lat), mi.pll(start_lon)
    try:
        import cartopy.crs as ccrs
    #    if not isinstance(m.proj, ccrs.Stereographic):
        #line, = m.plot([lat0],[lon0],'o-',color=color,linewidth=3,transform=ccrs.PlateCarree())
        line, = m.plot([lon0],[lat0],'o-',color=color,linewidth=3,transform=ccrs.Geodetic())
        print(f'starting lat:{lat0} lon:{lon0}')
    #    else:
    #        print('*** Issue with plotting as great circle in stereographic, reverting to rhumb lines ****: ')
    #        x0,y0 = m.invert_lonlat(lon0,lat0) #m(lon0,lat0)
    #        line, = m.plot([x0],[y0],'o-',color=color,linewidth=3)
    except Exception as e:
        print(f'*** Issue with plotting as great circle, reverting to rhumb lines ****: {e}')
        x0,y0 = m.invert_lonlat(lon0,lat0) #m(lon0,lat0)
        line, = m.plot([x0],[y0],'o-',color=color,linewidth=3)
    line.labels_points = []
    text = ('Press s to stop interaction\\n'
            'Press i to restart interaction\\n')
    return line

def stopandquit():
    'simple function to handle the stop and quit'
    lines.ex.wb.save()
    lines.ex.wb.close()
    ui.root.quit()
    ui.root.destroy()
    
def goto_cwd():
    'Program that changes the current directory to the path of the script: for use in finding extra files'
    from os.path import dirname, realpath
    from os import chdir
    from sys import argv
    if __file__:
        path = dirname(realpath(__file__))
    else:
        path = dirname(realpath(argv[0]))
    chdir(path)
    
def bind_move_window(ui,lines):
    'program to bind any move to the window to a redraw event'
    ui.w = ui.root.winfo_width()
    def redraw_when_moved(event):
        if not ui.w==ui.root.winfo_width():
            ui.w = ui.root.winfo_width()
            lines.get_bg(redraw=True)
            #lines.redraw_pars_mers()
    ui.root.bind('<Configure>',redraw_when_moved)

def Create_interaction(test=False,profile=None,**kwargs):
    'Main program to start the moving lines and set up all the map and interactions'
    
    warnings.simplefilter(action = "ignore", category = FutureWarning)
     
    goto_cwd()
    
    parser = argparse.ArgumentParser()
    parser.add_argument("-d", "--details", help="show help details", action="store_true", default=False)
    parser.add_argument("-v", "--verbose", help="show verbose print outs, for debugging", action="store_true", default=False)

    args = parser.parse_args()
    
    flabels = 'labels.txt'
    faero = 'aeronet_locations.txt' 
    
    if args.details:
        from os.path import isfile
        print("***********************************************************************")
        print("\n            Moving Lines, Research flight planning software\n")
        print("***********************************************************************")
        print("DOI: https://zenodo.org/doi/10.5281/zenodo.1478125")
        print("Version:", __version__)
        print("***********************************************************************")
        print("\n            Checking files\n")
        print("Profile file:",profile_filename)
        print(" ... exists: ",isfile(profile_filename))
        print("Platform file:",platform_filename)
        print(" ... exists: ",isfile(platform_filename))
        print("Icon file:",icon_filename)
        print(" ... exists: ",isfile(icon_filename))
        print("Labels file:",flabels)
        print(" ... exists: ",isfile(flabels))
        print("aeronet location file:",faero)
        print(" ... exists: ",isfile(faero))
        print("satellite TLE file:",'sat.tle')
        print(" ... exists: ",isfile('sat.tle'))
        print("satellite JSON file:",'sat.json')
        print(" ... exists: ",isfile('sat.json'))
        print("WMS list file:",'WMS.txt')
        print(" ... exists: ",isfile('WMS.txt'))
        
        from sys import exit
        exit()
    
    
    ui = window(tk.Tk()) #Create_gui()
    def echo(message,pre='..'):
        ui.tb.set_message(pre+message)
        print(pre+message)
    echo('Waiting on user input for profile')
    ui.progressbar.step(10)
    ui.progressbar.update()
    profile = Get_basemap_profile()
    if not profile:
        ui.root.quit()
        ui.root.destroy()
        print('Cancelled... Closing')
        return False,False
    ui.progressbar.step(10)
    ui.progressbar.update()
    echo('Creating basemap')
    m = mi.build_basemap(fig=ui.fig,profile=profile)
    ui.tb.m = m
    ui.progressbar.step(20)
    ui.progressbar.update()
    ui.ax1 = m
    ui.progressbar.step(5)
    ui.progressbar.update()
    if profile:
        sla,slo = profile['Start_lat'],profile['Start_lon']
    else:
        sla,slo = None,None
    line = init_plot(m,start_lat=sla,start_lon=slo,color='red')
    echo('init plot')
    ui.progressbar.step(5)
    ui.progressbar.update()
    try:
        echo('putting labels')
        line.labels_points = mi.plot_map_labels(m,flabels,alpha=0.4)
        ui.progressbar.step(20)
        ui.progressbar.update()
        echo('putting aeronet')
        line.aeronet_points = mi.plot_map_labels(m,faero,marker='*',skip_lines=2,color='y',textcolor='k',alpha=0.3,clip=True)
        ui.progressbar.step(20)
        ui.progressbar.update()
    except Exception as e:
        print('Problem with label files!',e)
    get_datestr(ui)
    echo('making the Excel connection')
    wb = ex.dict_position(datestr=ui.datestr,color=line.get_color(),profile=profile,
         version=__version__,platform_file=platform_filename,**kwargs)
    ui.progressbar.step(4)
    ui.progressbar.update()
    echo('Building the interactivity on the map')
    lines = mi.LineBuilder(line,m=m,ex=wb,tb=ui.tb,blit=True,verbose=args.verbose)
    try:
        import specialpoints as sp_mod
    except ModuleNotFoundError:
        from . import specialpoints as sp_mod
    lines.sp = sp_mod.special_points(wb=wb.wb, ax=lines.line.axes, ex_arr=lines.ex_arr, m=m, verbose=args.verbose)
    lines.sp.init_seg_positions()
    echo('Saving temporary excel file')
    savetmp(ui,wb)
    ui.progressbar.step(4)
    ui.progressbar.update()
    
    build_buttons(ui,lines)
    ui.tb.setup_scrub(ui.g)
    ui.progressbar.step(2)
    ui.progressbar.update()
    ui.progressbar.destroy()
    lines.get_bg(redraw=True)
    bind_move_window(ui,lines)
    
    lines.get_bg(redraw=True)
    echo('Ready for interaction',pre='')
    def stopandquit():
        'simple function to handle the stop and quit'
        lines.ex.wb.close()
        ui.root.quit()
        ui.root.destroy()

    ui.root.protocol('WM_DELETE_WINDOW',stopandquit)
    if not test:
        ui.root.mainloop()
    return lines,ui

if __name__ == "__main__":
    lines,ui = Create_interaction(test=False)

