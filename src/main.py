import sys, os, subprocess, signal
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import GLib, Gtk, Adw

Adw.init()


class Centrum(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="cc.rootsource.arctine.Centrum"
        )

        GLib.set_application_name("ArctineOS Centrum")

        self.builder = Gtk.Builder(self)
        self.builder.add_from_file("blp/window.ui")

        
        
    def do_activate(self):
        window = self.builder.get_object("main_window")
        window.set_application(self)
        window.present()

    def on_sidebar_activated(self, listbox, row):
        print("Sidebar row activated...I guess?", row)
        
#        window.set_application(self)
        
        
app = Centrum()
app.run(sys.argv)