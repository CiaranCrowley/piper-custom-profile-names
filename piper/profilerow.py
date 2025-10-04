# SPDX-License-Identifier: GPL-2.0-or-later

import sys
from typing import Optional

import gi

from piper.ratbagd import RatbagdProfile

from .util.gobject import connect_signal_with_weak_ref

gi.require_version("Gtk", "3.0")
from gi.repository import GObject, Gtk, Gdk  # noqa

from piper.util.config import get_profile_name, set_profile_name


@Gtk.Template(resource_path="/org/freedesktop/Piper/ui/ProfileRow.ui")
class ProfileRow(Gtk.ListBoxRow):
    """A Gtk.ListBoxRow subclass containing the widgets to display a profile in
    the profile poper."""

    __gtype_name__ = "ProfileRow"

    title: Gtk.Label = Gtk.Template.Child()  # type: ignore

    title_entry: Gtk.Entry = Gtk.Template.Child()  # type: ignore


    def __init__(self, profile: RatbagdProfile, device, *args, **kwargs) -> None:
        Gtk.ListBoxRow.__init__(self, *args, **kwargs)
        self._profile = profile
        self._device = device

        connect_signal_with_weak_ref(
            self, self._profile, "notify::disabled", self._on_profile_notify_disabled
        )

        name = get_profile_name(profile, device) or profile.name or f"Profile {profile.index}"
        self.title.set_text(name)

        self.title_entry.connect("activate", self._finish_rename)
        self.title_entry.connect("focus-out-event", self._finish_rename)

        self.title.set_text(name)
        self.show_all()
        self.set_visible(not profile.disabled)

        self.connect("button-press-event", self._on_right_click)

    def _on_profile_notify_disabled(
        self, profile: RatbagdProfile, pspec: Optional[GObject.ParamSpec]
    ) -> None:
        self.set_visible(not profile.disabled)

    @Gtk.Template.Callback("_on_delete_button_clicked")
    def _on_delete_button_clicked(self, button: Gtk.Button) -> None:
        if not self._profile.is_active:
            self._profile.disabled = True
        else:
            # TODO: display this in the app
            print("Trying to disable the active profile", file=sys.stderr)

    def set_active(self) -> None:
        """Activates the profile paired with this row."""
        self._profile.set_active()

    @GObject.Property
    def name(self) -> str:
        return self.title.get_text()

    @GObject.Property
    def profile(self) -> RatbagdProfile:
        return self._profile

    def _on_right_click(self, widget, event):
        if event.type == Gdk.EventType.BUTTON_PRESS and event.button == 3:  # right-click
            menu = Gtk.Menu()
            rename_item = Gtk.MenuItem(label="Rename")
            rename_item.connect("activate", self._start_rename)
            menu.append(rename_item)
            menu.show_all()
            menu.popup_at_pointer(event)

    def _start_rename(self, _):
        self.title.hide()
        self.title_entry.show()
        self.title_entry.set_text(self.title.get_text())
        self.title_entry.grab_focus()

    def _finish_rename(self, widget, _event=None):
        new_name = self.title_entry.get_text().strip()
        if new_name:
            set_profile_name(self._profile, self._device, new_name)
            self.title.set_text(new_name)
        self.title_entry.hide()
        self.title.show()

