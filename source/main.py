import sys, os, subprocess, signal, platform, threading, gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import GLib, Gtk, Adw, Gio
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent
ROOT_DIR = Path(SOURCE_DIR).resolve().parent
UTENSILS = SOURCE_DIR / "scripts" / "utensils.sh"

CENTRUM_VERSION = "0.59"

Adw.init()

class Centrum(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="cc.rootsource.arctine.Centrum"
        )

        GLib.set_application_name("ArctineOS Centrum")

        self.builder = Gtk.Builder(self)
        self.builder.add_from_file(str(SOURCE_DIR / "interface/window.ui"))
        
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
        
        self.progress_dialog = self.builder.get_object("progress_dialog")
        self.output_view = self.builder.get_object("output_view")
        self.output_buffer = self.output_view.get_buffer()
        
        self.progress_button = self.builder.get_object("progress_button")
        self.progress_title = self.builder.get_object("progress_title")
        self.progress_button.set_visible(False)
        self.spinner = self.builder.get_object("spinner")
        
        self.about_logo = self.builder.get_object("about_logo")

        # Set values
        about_os_label.set_title(about_os_name)
        about_os_label.set_subtitle(about_os_version)
        about_session_label.set_subtitle(about_gnome_version)
        about_centrum_label.set_subtitle(CENTRUM_VERSION)
        
        self.about_logo.set_from_file(str(ROOT_DIR / "assets/icons/centrum.svg"))
        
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
            self.Utensils_run("Resetting settings...", "sreset")
        
    def open_about(*args):
        subprocess.Popen(["gnome-control-center", "system", "about"])
        
    def open_website(*args):
        Gio.AppInfo.launch_default_for_uri("https://arctine.rootsource.cc/OS", None)
        
    def open_bad_apple_muhehehe(*args):
        Gio.AppInfo.launch_default_for_uri("https://youtu.be/FtutLA63Cp8", None)
        

    def start_update(self, button):
        if self.check_only.get_active():
            mode = "check"
            update_title = "Checking for updates..."
        else:
            mode = "update"
            update_title = "Updating system..."
            
        autoapply = self.autoapplychkbx.get_active()
        
        print(f"selected mode        : {mode}")
        print(f"reboot after install?: {autoapply}")
        
        self.progress_dialog.present(self.window)
        self.Utensils_run(update_title, "update", mode, str(autoapply))
#        subprocess.run(["bash", str(UTENSILS), "update", mode, str(autoapply)], check=True)
        
    def Utensils_run(self, title, cmd, *args):
        self.output_buffer.set_text("")
        self.progress_button.set_visible(False)
        self.spinner.set_visible(True)
        self.spinner.start()
        self.progress_title.set_label(title)

        # run Utensils
        self.spinner.start()

        process = subprocess.Popen(
            ["bash", str(UTENSILS), cmd, *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        def get_out():
            for line in process.stdout:
                GLib.idle_add(self.Utensils_append_out, line)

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
        self.spinner.stop()
        self.spinner.set_visible(False)
        self.progress_button.set_visible(True)

        if returncode == 0:
            print("Utensils: exited successfully :p")
            self.progress_button.set_label("OK")
        else:
            print(f"Utensils: exited w/ code {returncode}")
            self.progress_button.set_label("Close")

        return GLib.SOURCE_REMOVE

    def on_progress_close(self, *args):
        self.progress_dialog.close()

app = Centrum()
app.run(sys.argv)