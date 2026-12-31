# shellcheck shell=bash
pkgname=centrum
pkgver=0.59
pkgrel=2
pkgdesc="System management app for ArctineOS"
arch=('x86_64')
url="https://github.com/ArctineLabs/Centrum"
license=('GPL3')
options=(!strip)
depends=(
    'bootc'
    'dconf'
    'dconf-editor'
    'gnome-control-center'
    'gnome-shell'
    'gtk4'
    'libadwaita'
    'python'
    'python-gobject'
    'xdg-utils'
    'zenity'
)

package() {
    # Python/Bash part
    install -Dm755 "$srcdir/../source/scripts/utensils.sh" "$pkgdir/usr/lib/centrum/python/scripts/utensils.sh"
    install -Dm644 "$srcdir/../source/interface/window.ui" "$pkgdir/usr/lib/centrum/python/interface/window.ui"
    install -Dm644 "$srcdir/../source/main.py" "$pkgdir/usr/lib/centrum/python/main.py"

    # Icon part
    install -Dm644 "$srcdir/../assets/icons/centrum.svg" "$pkgdir/usr/lib/centrum/assets/icons/centrum.svg"
    install -Dm644 "$srcdir/../assets/icons/centrum.svg" "$pkgdir/usr/share/icons/hicolor/scalable/apps/centrum.svg"

    # Launchers!
    install -Dm755 "$srcdir/../packaging/centrum" "$pkgdir/usr/bin/centrum"
    install -Dm644 "$srcdir/../packaging/cc.rootsource.arctine.Centrum.desktop" "$pkgdir/usr/share/applications/cc.rootsource.arctine.Centrum.desktop"

    # Licence (why didn't I spell the file with two Cs??)
    install -Dm644 "$srcdir/../LICENSE" "$pkgdir/usr/share/licenses/centrum/LICENSE"
}