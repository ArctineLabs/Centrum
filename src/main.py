import sys, os, subprocess, signal, platform, threading, gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import GLib, Gtk, Adw
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent
UTENSILS = SOURCE_DIR / "scripts" / "utensils.sh"

CENTRUM_VERSION = "0.56"

Adw.init()

def Utensils_run(self, cmd):
    self.output_buffer.set_text("")
    
    # run Utensils
    process = subprocess.Popen(
        ["bash", str(UTENSILS), cmd],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    
    def get_out():
        for line in process.stdout:
            GLib.idle_add(self.append_output, line)
            
        process.wait()
        GLib.idle_add(self.Utensils_fin, process.returncode)
        
    threading.Thread(
        target=get_out,
        daemon=True
    ).start()
    
def Utensils_append_out(self, line):
    buffer = self.output_buffer
    buffer.insert(buffer.get_end_iter(), line)
    
    # keep latest output visible
    self.output_view.scroll_to_iter(
        buffer.get_end_iter(), 0, False, 0, 0
    )
    
    return GLib.SOURCE_REMOVE

def Utensils_fin(self, returncode):
    if returncode == 0:
        print("Utensils: exited successfully :p")
    else:
        print(f"Utensils: exited w/ code {returncode}")
        
    return GLib.SOURCE_REMOVE

class Centrum(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="cc.rootsource.arctine.Centrum"
        )

        GLib.set_application_name("ArctineOS Centrum")

        self.builder = Gtk.Builder(self)
        self.builder.add_from_file("src/interface/window.ui")
        
        # Values from the system
        os_info = platform.freedesktop_os_release()
        about_os_name = os_info.get("NAME", "Unknown OS")
        about_os_version = os_info.get("VERSION_ID", "")
        
        #: oh god i'm horrible at naming variables
        about_gnome_version = (
            subprocess.check_output(['gnome-shell', '--version'], text=True)
            .removeprefix("GNOME Shell ")
            .strip()
        )

        # UI objects
        about_os_label = self.builder.get_object("about_os")
        about_session_label = self.builder.get_object("about_session")
        about_centrum_label = self.builder.get_object("about_centrum")
        self.split_view = self.builder.get_object("split_view")
        self.autoapplychkbx = self.builder.get_object("auto_apply_checkbox")
        self.check_only = self.builder.get_object("check_only")

        # Set labels
        about_os_label.set_title(about_os_name)
        about_os_label.set_subtitle(about_os_version)
        about_session_label.set_subtitle(about_gnome_version)
        about_centrum_label.set_subtitle(CENTRUM_VERSION)
        
    def do_activate(self):
        self.window = self.builder.get_object("main_window")
        self.window.set_application(self)
        self.window.present()

    def on_sidebar_activated(self, sidebar):
        self.split_view.props.show_content = True
        
    def usroverlay(*args):
        subprocess.Popen(["bash", str(UTENSILS), "ulfs"])
        
    def open_dconf_editor(*args):
        subprocess.Popen(["dconf-editor"])
        
    def togglerollback(*args):
        subprocess.Popen(["bash", str(UTENSILS), "rollback"])
        
    def import_dconf(*args):
        subprocess.run(["bash", str(UTENSILS), "dload"], check=True)

    def export_dconf(*args):
        subprocess.run(["bash", str(UTENSILS), "dsave"], check=True)
        
    def reset_settings(self, *args):
        dialogue = Adw.AlertDialog(
            heading="Reset all personal settings?",
            body=(
                "Your personal files and apps remain untouched.\n"
                "Please make sure to save all your work before "
                "continuing, as this action will log you out."
            )
        )

        dialogue.add_response("cancel", "_Cancel")
        dialogue.add_response("reset", "_Reset")

        dialogue.set_response_appearance(
            "reset",
            Adw.ResponseAppearance.DESTRUCTIVE
        )

        dialogue.set_default_response("cancel")
        dialogue.set_close_response("cancel")

        dialogue.choose(
            self.window,
            None,
            self.reset_settings_response
        )
        
    def reset_settings_response(self, dialog, task):
        response = dialog.choose_finish(task)

        if response == "reset":
            self.progress_dialog.present(self.window)
            self.Utensils_run("sreset")
        
    def open_about(*args):
        subprocess.Popen(["gnome-control-center", "system", "about"])
        
    def open_website(*args):
        subprocess.Popen(["xdg-open", "https://arctine.rootsource.cc/OS"])
        
    def start_update(self, button):
        if self.check_only.get_active():
            mode = "check"
        else:
            mode = "update"
            
        autoapply = self.autoapplychkbx.get_active()
        
        print(f"selected mode        : {mode}")
        print(f"reboot after install?: {autoapply}")
        
        subprocess.run(["bash", str(UTENSILS), "update", mode, str(autoapply)], check=True)

        
#        window.set_application(self)
        
        
app = Centrum()
app.run(sys.argv)