#!/bin/bash

main() {
    case $1 in
        ulfs)
            unlockFilesystem
        ;;
    esac
}

unlockFilesystem() {
    zenity --notification --text "$(sudo -A bootc usr-overlay)" || zenity --error --text="Failed to send usr-overlay request. This can be due to an authentication error, or an issue with bootc itself."
}

main "$*"