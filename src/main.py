import sys, os, subprocess, signal, platform
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import GLib, Gtk, Adw
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent
UTENSILS = SOURCE_DIR / "scripts" / "utensils.sh"

CENTRUM_VERSION = "0.56"

Adw.init()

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
        window = self.builder.get_object("main_window")
        window.set_application(self)
        window.present()

    def on_sidebar_activated(self, sidebar):
        self.split_view.props.show_content = True
        
    def usroverlay(*args):
        subprocess.Popen(["bash", str(UTENSILS), "ulfs"], check=True)
        
    def open_dconf_editor(*args):
        subprocess.Popen(["dconf-editor"])
        
    def togglerollback(*args):
        subprocess.Popen(["bash", str(UTENSILS), "rollback"], check=True)
        
    def import_dconf(*args):
        subprocess.run(["bash", str(UTENSILS), "dload"], check=True)

    def export_dconf(*args):
        subprocess.run(["bash", str(UTENSILS), "dsave"], check=True)
        
    def reset_settings(*args):
        subprocess.run(["bash", str(UTENSILS), "sreset"], check=True)
        
    def open_about(*args):
        subprocess.Popen(["gnome-control-center", "system", "about"], check=True)
        
    def open_website(*args):
        subprocess.Popen(["xdg-open", "https://arctine.rootsource.cc/OS"], check=True)
        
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