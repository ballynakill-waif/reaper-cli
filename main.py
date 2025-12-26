import click
import sys, subprocess, os
sys.path.append( os.environ['HOME'] + '/Applications/rcli/packages')
import time
import re
import reapy as yik
from reapy import reascript_api as RPR
import ast
import pretty_errors
from basic import track_defaults
import keyboard
import configparser
from rich import console
import rich, os
from rich import print
from rich.console import Console
import click_completion 
current_script_path = os.path.abspath(__file__)
git_root = os.path.dirname(current_script_path)
global config_file_path
config_file_path = os.path.join(git_root, 'xonf', 'config.ini')
global config
config = configparser.ConfigParser()
config.read(os.path.abspath(config_file_path))
console = Console(width=config.getint('console', 'width'))
click_completion.init()

def pause_on_space_prompt(message):
    while True:
        print(message + " (yes/no): ", end='', flush=True)
        

        if keyboard.is_pressed('space'):

            state = RPR.GetToggleCommandState(1008)  # Command ID for "Time selection auto punch"
            if state == 0:
                RPR.Main_OnCommandEx(40044, 0, 0)  # Enable "Time selection auto punch"
            else:
                pass
            # RPR.OnPauseButton()
            print("\nREAPER paused.")
            return True
        
        user_input = input().lower()
        if user_input == "yes" or user_input == "y":

            state = RPR.GetToggleCommandState(1008)  # Command ID for "Time selection auto punch"
            if state == 0:
                RPR.Main_OnCommandEx(40044, 0, 0)  # Enable "Time selection auto punch"
            else:
                pass
            return True
        elif user_input == "no" or user_input == "n":
            return False
        else:
            print("Please enter either 'yes' or 'no'.")
class TrackMonitor():
    """Docstring for ReaperClass. """
    def __init__(self, MonitorState):
        """TODO: to be defined.

        :MonitorState: TODO

        """
        self._MonitorState = MonitorState
    def dial_monitor_state(self):
        if self._MonitorState == 'off':
            RPR.Main_OnCommand(40492, 0)
        elif self._MonitorState == 'on':
            RPR.Main_OnCommand(40493, 0)
        elif self._MonitorState == 'auto':
            RPR.Main_OnCommand(40494, 0)


@click.group()
def cli():
    pass

@cli.command()
@click.argument('filename', required=False, default=None)
def open(filename):
    """ open an instance of the reaper app
    """
    if filename:
        subprocess.run(["open", "-a", "/Applications/REAPER.app", f"{filename}"])
        print("filename detected ...")
        print("subprocess has attempted to open reaper application w/ filename")
    else:
        subprocess.run(["open", "-a", "/Applications/REAPER.app"])
        print("subprocess has attempted to open reaper application")



@cli.command()
@click.argument("track_indices", nargs=-1, type=int)
def mute_tracks(track_indices):
    """
    Mutes one or more tracks in Reaper.
    """
    for track_index in track_indices:
        track = RPR.GetTrack(0, track_index -1)
        RPR.SetMediaTrackInfo_Value(track, "B_MUTE", 1)


@cli.command()
@click.argument("track_index", nargs=-1, type=int)
@click.argument("pan_value", nargs=1, type=int)
def pan_tracks(track_index, pan_value):
    # from reaper_python import *
    for item in track_index:

        track = RPR.GetTrack(0, item)
        RPR.SetMediaTrackInfo_Value(track, "D_PAN", pan_value)
        print('set track ' + str(item) + ' with pan value: ' + str(pan_value))

@cli.command()
@click.argument('new_start_measure', type=int)
def set_project_start_measure(new_start_measure):
    # Get the current project length in measures
    project_length_measures = RPR.GetProjectLength(0)
    
    # Calculate the new project start position based on the measure value
    new_start_position = RPR.TimeMap2_beatsToTime(0, new_start_measure, 1)
    
    # Set the new start position as a marker at index 0
    RPR.SetProjectMarkerPosition(0, False, new_start_position, 0, 0)
    
    # Update the project length if necessary
    if new_start_measure > project_length_measures:
        new_project_length = new_start_measure
        RPR.SetProjectLength(new_project_length, False)
    
    click.echo(f"Project start measure set to {new_start_measure}.")

@cli.command()
def enable_preroll():
    """TODO: Docstring for enable_preroll.
    :returns: TODO

    """
    RPR.Main_OnCommand(41819, 0)

@cli.command()
@click.argument('measure', default=0)
def posit(measure, beat=0, proj=0):
    """
    move reaper cursor to position x
    """
    target = RPR.TimeMap2_beatsToTime(proj, beat, measure)
    RPR.SetEditCurPos(target[0], True, True)
    print(target[0])


@cli.command()
@click.argument('cast', type=int)
@click.argument('release', type=int)
@click.option('--cast_beat', type=int, default=0)
@click.option('--release_beat', type=int, default=0)
@click.option('--proj', type=int, default=0)
@click.option('--absolute', is_flag=True, default=True, help="Set absolute claim versus relative")
def claim(cast, release, cast_beat, release_beat, proj, absolute):
    """
    make reaper time selection x, y
    """
    # Set start of selection
    gamble = RPR.TimeMap2_beatsToTime(proj, cast_beat, cast)
    RPR.SetEditCurPos(gamble[0], True, False)
    # Set end of selection
    if release > cast and absolute is True:
        print("selection set as absolute claim")
        release = release - cast

    jackpot = RPR.TimeMap2_beatsToTime(proj, release_beat, release)
    RPR.MoveEditCursor(jackpot[0], True)
    # Move cursor to begining of selection
    RPR.SetEditCurPos(gamble[0], True, False)
    print(str(gamble[0]) + ' is the beginning and ' + str(jackpot[0]) + ' is the end of the time selection')
    # RPR.Main_OnCommandEx(40290, 0, 0)

@cli.command()
@click.option('--bpm', type=float, required=False, help='New BPM value')
@click.option('--sig', type=str, required=False, help='Set time signature value')
@click.option('--proj', type=int, required=False, default=0, help='Project index')
@click.option('--ptidx', type=int, required=False, default=-1, help='Point index, if value is -1 then set time marker')
@click.option('--timemark', type=int, required=False, default=0, help="Set time signature absolute position")
@click.option('--measuremark', type=int, required=False, default=-1, help="Set time signature position")
@click.option('--beatmark', type=float, required=False, default=-1, help="Set time sig:nature position")
@click.option('--marker_bpm', type=float, default=0, help='Beats per minute')
@click.option('--timesig_num', type=int, default=0, help='Time signature numerator')
@click.option('--timesig_denom', type=int, default=0, help='Time signature denominator')
@click.option('--lineartempo', type=bool, default=True, help='Boolean for Linear tempo')
@click.option('--verbose', is_flag=True, type=bool, default=False, help="Increment verbosity")
def signature(proj, ptidx, timemark, measuremark, beatmark, marker_bpm, timesig_num, timesig_denom, lineartempo, bpm, sig, verbose):
    """
    Set bpm, time-signature, and metronome
    """
    # Connect to the Reaper API
    # RPR.Connect(0)

    # Get the current project
    project = yik.Project()
    if sig or timesig_num or timesig_denom:
        # Separate sig into numerator, and denominator for timesignature settings
        parts = re.split(r'\W+', sig)
        timesig_num = int(parts[0].strip())
        timesig_denom = int(parts[1].strip())
        # Set marker_bpm to bpm if bpm exist
        if bpm:
            marker_bpm = bpm

        # debuger
        if verbose:
            print("proj:", proj)
            print("ptidx:", ptidx)
            print("timemark:", timemark)
            print("measuremark:", measuremark)
            print("beatmark:", beatmark)
            print("marker_bpm:", marker_bpm)
            print("timesig_num:", timesig_num)
            print("timesig_denom:", timesig_denom)
            print("lineartempo:", lineartempo)
        # Set the new time signature value
        RPR.SetTempoTimeSigMarker(proj,
                ptidx,
                timemark,
                measuremark,
                beatmark,
                marker_bpm,
                timesig_num,
                timesig_denom,
                lineartempo
                                  )
    if bpm and not sig:
        # Set the new BPM value
        RPR.SetCurrentBPM(proj, bpm, False)

    # Save the project
    # project.save()
    # Disconnect from the Reaper API
    RPR.Main_OnCommand(41820, 0)

    click.echo(f'BPM changed to {bpm} successfully.')
    click.echo(f'Time signature changed to {sig} successfully.')


@cli.command()
@click.option('--profile', '-p', type=click.Choice(['standard', 'auto', 'recent',
                                                    'binary']), 
              default=None, help='Choose the rendering settings for the app')
@click.argument('filename', required=False, default=None)
def project_render(filename, profile):
    """
    render project as audio file

    :filename: TODO
    :returns: TODO

    """
    if profile is None:
        wizard = config.get('rendering', 'profile')
    else:
        wizard = profile

    if wizard == 'standard':
        RPR.Main_OnCommand(40015, 0)
        # this is the command id for 'File: render project to disk ...'
    elif wizard == 'auto':
        RPR.Main_OnCommand(42230, 0)
    elif wizard == 'recent':
        RPR.Main_OnCommand(41824, 0)
    elif wizard == 'binary':
        try:
            subprocess.run(["/Applications/REAPER.app/Contents/MacOS/REAPER", "-renderproject", f"{filename}"])
        except Exception as e:
            print('filename need be set')
            raise e

@cli.command()
def metronome_settings():
    """
    open settings for metronome in the reaper gui
    """
    RPR.Main_OnCommandEx(40363, 0, 0)

@cli.command()
def render_random():
    """
    renders project to file
    """
    state = RPR.GetToggleCommandState(41824)  # Command ID for "Time selection auto punch"
    if state == 0:
        RPR.Main_OnCommandEx(41824, 0, 0)  # Enable "Time selection auto punch"
    else:
        RPR.Main_OnCommandEx(40290, 0, 0)  # Enable "Normal" recording mode

@cli.command()
def toggle_auto_punch_selected_items():
    state = RPR.GetToggleCommandState(41825)  # Command ID for "Auto-punch selected items"
    if state == 0:
        RPR.Main_OnCommandEx(41825, 0, 0)  # Enable "Auto-punch selected items"
    else:
        RPR.Main_OnCommandEx(40290, 0, 0)  # Enable "Normal" recording mode

@cli.command()
def toggle_auto_punch():
    """
    a true/false toggle for reaper's auto-punch time selection recording mode.
    """
    state = RPR.GetToggleCommandState(40076)  # Command ID for "Time selection auto punch"
    if state == 0:
        RPR.Main_OnCommandEx(40076, 0, 0)  # Enable "Time selection auto punch"
    else:
        RPR.Main_OnCommandEx(40252, 0, 0)  # Enable "Normal" recording mode

@cli.command()
@click.option('--state', type=click.Choice(['on', 'off', 'auto'], case_sensitive=False), help='set the recording track monitor')
def monitor(state):
    """TODO: Docstring for monitor.

    :state: TODO
    :returns: TODO

    """
    track_instance = TrackMonitor(state)
    track_instance.dial_monitor_state()

@cli.command()
@click.option('--delay', type=int, required=False, help='Delay record by x seconds')
@click.option('--monitor', type=click.Choice(['on', 'off', 'auto'], case_sensitive=False), help='set the recording track monitor')
@click.option('--interface', '-i', is_flag=True, required=False, default=False, help='Launch the recorder with a cli prompt for controls')
def rec(delay, monitor, interface):
    """
    starts recording if record state is 0
    """
    track_instance = TrackMonitor(monitor)
    track_instance.dial_monitor_state()
    if delay:
        for i in range(delay):
            print(f"\r{i+1}", end="")
            time.sleep(1)
    state = RPR.GetToggleCommandState(1013)  # Command ID for "Time selection auto punch"
    if state == 0:
        RPR.Main_OnCommandEx(1013, 0, 0)  # Enable "Time selection auto punch"
    else:
       pass
    if interface:
        answer = pause_on_space_prompt("Is recording finished?")
        if answer:
            print("User chose 'yes'")
        else:
            print("User chose 'no'")

@cli.command()
@click.option('--delay', type=int, required=False, help='Delay record by x seconds')
def play(delay):
    """
    starts recording if record state is 0
    """
    if delay:
        for i in range(delay):
            print(i+1)
            time.sleep(1)
    state = RPR.GetToggleCommandState(1007)  # Command ID for "Time selection auto punch"
    if state == 0:
        RPR.Main_OnCommandEx(1007, 0, 0)  # Enable "Time selection auto punch"
    else:
        pass

@cli.command()
@click.option('--delay', type=int, required=False, help='Delay record by x seconds')
def pause(delay):
    """
    pauses recording/play if record state is 0
    """
    if delay:
        for i in range(delay):
            print(i+1)
            time.sleep(1)
    state = RPR.GetToggleCommandState(1008)  # Command ID for "Time selection auto punch"
    if state == 0:
        RPR.Main_OnCommandEx(40044, 0, 0)  # Enable "Time selection auto punch"
    else:
        pass

@cli.command()
@click.argument('filename', type=str, nargs=1, default=None)
def project_new(filename):
    """

    :filename: TODO
    :returns: TODO

    """
    from reathon.nodes import Project, Track

    project = Project(
            Track()
            )

    extension = "RPP"

    if not filename.endswith(extension):
        filename += "." + extension
    project.write(filename)

@cli.command()
@click.option('--preset', type=str, required=False, default=None, help='calls preset template from scripting')
@click.option('--log', type=str, required=False, default=track_defaults, help='calls preset template from scripting')
@click.argument('args', type=str, nargs=-1, default=None)
def track(preset, log, args):
    """
    a track tool - loads templates, or creates tracks
    """

    import sys
    sys.path.append('/Users/hecate/Applications/rcli/packages')
    from packages import basic
    if preset == 'bare':
        basic.bare()
        basic.kit()
    elif preset == 'kit':
        if log is not track_defaults:
            basic.kit(ast.literal_eval(log))
        else:
            basic.kit(log)
    else:
        basic.setup(args)

@cli.command()
def contrive():
    print(track_defaults)


@cli.command()
@click.option("--verbose", is_flag=True, default=False, help="print activity")
def arm_tracks(verbose):
    """
    Track: Toggle record arm for selected tracks

    :debug: TODO
    :returns: TODO

    """
    RPR.Main_OnCommand(9, 0)

@cli.command()
@click.option('--proj', type=int, required=False, default=0, help='Project to add marker to.')
@click.option('--isrgn', type=bool, required=False, default=False, help='True if marker is a region.')
@click.option('--rgnend', required=False, default=0, help='End position of region marker.')
@click.option('--name', required=False, default=None, help='Name of marker.')
@click.option('--wantidx', type=int, required=False, default=1, help='True if index of new marker is desired.')
@click.option('--color', type=str, required=False, default=0, help='Rgb coloring (rr.gg.bb) of marker.')
@click.option('--offset', type=str, required=False, default=None,
              help='Offset by measures if beginning of song doesn\'t coincide with first measure.'
              )
@click.argument('pos', type=str, default=None)
def marker(proj, isrgn, pos, rgnend, name, wantidx, color, offset):
    """
    Create reaper timeline marker
    """

    # Separate sig into numerator, and denominator for timesignature settings
    if re.search(r'\W+', pos):
        parts = re.split(r'\W+', pos)
        measure = int(parts[0].strip())
        beat = int(parts[1].strip())
    else:
        measure, beat = int(pos), 0
    # Calculate offset
    if offset:
        if re.search(r'\W+', offset):
            parts = re.split(r'\W+', offset)
            offset_bar = int(parts[0].strip())
            offset_beat = int(parts[1].strip())
            measure, beat = measure - offset_bar, beat - offset_beat
        else:
            measure, beat = measure - int(offset), beat

    # Create position in seconds from beat 
    target = RPR.TimeMap2_beatsToTime(proj, beat, measure)
    RPR.SetEditCurPos(target[0], True, True)
    print(target[0])
    if color != '0':
        if re.search(r'\W+', color):
            parts = re.split(r'\W+', color)
            red = int(parts[0].strip())
            green = int(parts[1].strip())
            blue = int(parts[2].strip())
            RPR.AddProjectMarker2( proj, isrgn, target[0], rgnend, name, wantidx, RPR.ColorToNative(red, green, blue) )
        else:
            print("Color specifications are not meet. Check color string.")
    else:
        RPR.AddProjectMarker2( proj, isrgn, target[0], rgnend, name, wantidx, int(color) )

@cli.command()
@click.argument('mark', type=int, required=False)
def snap(mark):
  """
  make time selection between edit curser and marker

  :pos: TODO
  :returns: TODO

  """
  from reapy import reascript_api as R
  cursor_position = R.GetCursorPosition()

  for i in range(0, R.CountProjectMarkers(0, 1, 0)[0]):
	  
	  

	  ( retval,

	  idx, isrgnOut, posOut, 
	  rgnendOut, nameOut, markrgnindexnumberOut ) = R.EnumProjectMarkers(i, 
	  0, 
	  True, 1, 1, 1



	   )
	  if posOut > cursor_position:
		  markerIndex = i
		  break
	  


  if markerIndex > 0:
	  prev_m_pos = R.EnumProjectMarkers(markerIndex -1,
	  
	  0, 
	  True, 1, 1, 1

   )[3]
	  R.GetSet_LoopTimeRange(True, False, prev_m_pos, cursor_position, False)

	  
  print(retval, idx, isrgnOut, posOut, rgnendOut, nameOut, markrgnindexnumberOut)

  print("Snaping to", prev_m_pos)
