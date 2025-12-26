#!/usr/local/bin/python3

import pretty_errors
import reapy
from reapy import reascript_api as RPR
from rich import print
# Connect to Reaper
reapy.connect()

# create a new project
global project


try:
    project = reapy.Project()
except AttributeError as e:
    print("Error: Reapy module does not have EnumProjects attribute. Ensure that REAPER64 is running.")
except Exception as e:
    print(f"Error: {e} \nEnsure that REAPER64 is running.")
# create three tracks

track_defaults = {
    "DBUS": 1,
    "OVERHEAD": 2,
    "RIDE": 3,
    "HHAT": 4,
    "UNDERSNARE": 6,
    "KICK": 7
}
def bare():
    """TODO: Docstring for bare.
    :returns: TODO
    bare returns basic template for reaper-python

    """
    # Add the tracks to the project
    vocal_track = project.add_track(name="VOCALS_TRACK")
    guitar_track = project.add_track(name="GUITAR_TRACK")
    bass_track = project.add_track(name="BASS_TRACK")
    print("Track vocal track created at" + str(vocal_track))
    print("Track guitar track created at" + str( guitar_track ))
    print("Track bass track created at" + str( bass_track ))
    # Set hardware inputs on each track
    RPR.SetMediaTrackInfo_Value(RPR.GetTrack(0, 2), "I_RECINPUT", 0) # Get track gets project, then track, all 8 mono inputs range from 0-7
    RPR.SetMediaTrackInfo_Value(RPR.GetTrack(0, 1), "I_RECINPUT", 1)
    RPR.SetMediaTrackInfo_Value(RPR.GetTrack(0, 0), "I_RECINPUT", 3)
    
def super(number):
    """TODO: Docstring for super.

    :number: TODO
    :returns: TODO

    """
    RPR.InsertTrackAtIndex(number, True)
    parent_folder_track = RPR.GetTrack(0, RPR.CountTracks(0) - 1) # returns track object
    # bundle.append(parent_folder_track)
    RPR.ShowConsoleMsg("\
                       Leader is" + str(parent_folder_track))
    # Get the parent folder track
    RPR.GetSetMediaTrackInfo_String(parent_folder_track, "P_NAME", "DRUM_BIN", True)
    return parent_folder_track
    
def kit(track_names=track_defaults):
    """TODO: Docstring for kit.
    :returns: TODO

    """
    # Bluk addition of tracks {{{ #
    # Get the number of tracks in the project
    num_tracks = RPR.CountTracks(0)
    RPR.ShowConsoleMsg( "There are " + str(num_tracks) + " tracks in the current project" )
    
    
    
    bundle = []
    parent_folder_track = super(num_tracks)
    # Insert a new track at the MAX index
    
    # Create the child tracks
    for name, input_value in track_names.items():  # Assuming you have 8 mono input tracks
        child_track_index = RPR.CountTracks(0) -1
        RPR.InsertTrackAtIndex(child_track_index, True)
        child_track = RPR.GetTrack(0, child_track_index) # returns track object, +1 to account for 0 indexing
        RPR.ShowConsoleMsg('\
                Current child is ' + str(child_track) +
                '\
                Parent to child is ' + str(parent_folder_track)
                           )
        bundle.append(child_track)
        print(f"{child_track_index}: [ [i]{name}[/i], [violet]{input_value}[/violet] ], [u cyan]'{child_track}'[/u cyan]" )
    
        # Set the parent folder of the child track
        RPR.GetSetMediaTrackInfo_String(child_track, "P_PARTRACK", bundle[0], True)
    
        # Set the folder depth of the child track
        RPR.SetMediaTrackInfo_Value(bundle[0], "I_FOLDERDEPTH", 1) # docs says 1=track is a folder parent
        # Set the track name
        RPR.GetSetMediaTrackInfo_String(child_track, "P_NAME", name, True)
        # Set the hardware input
        RPR.SetMediaTrackInfo_Value(child_track, "I_RECINPUT", input_value - 1)
    # Optionally, you can set the folder compacting mode
    RPR.SetMediaTrackInfo_Value(bundle[0], "I_FOLDERCOMPACT", 2)
    RPR.SetTrackColor(bundle[0], RPR.ColorToNative(67, 61, 61))  # Assuming you want to set the color to red (255, 0, 0)
    for i in range(4, RPR.CountTracks(0)):
            RPR.SetTrackColor(RPR.GetTrack(0, i), RPR.ColorToNative(100, 100, 111))
    print(bundle)
    # }}}  Bluk addition of tracks #
def setup(bundle):

    """TODO: Docstring for setup.
    :returns: TODO

    """
    for arg in bundle:
        tracktitle = arg.lower()
        tracktitle = project.add_track(name=arg.upper())
