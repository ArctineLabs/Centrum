#!/bin/bash

set -o pipefail
# shellcheck disable=SC1091
source /etc/os-release

main() {
    case $1 in
        ulfs)
            unlockFilesystem
        ;;

        sreset)
            settingsReset
        ;;

        dsave)
            dconfDump
        ;;

        dload)
            dconfRestore
        ;;

        rollback)
            rollbackToggle
        ;;

        update)
            shift
            bootcUpdate "$@"
        ;;

        *)
            echo "E: This tool is meant for Centrum, not as a standalone CLI. Only use this if you know what you are doing."
            exit 1
        ;;
    esac
}

bootcUpdate() {
    case $1 in
        check)
            COMMAND=(bootc update --check)
            UPD_TITLE="Checking for updates..."
        ;;
        update)
            if [[ $2 == True ]]; then
                COMMAND=(bootc update --apply)
            else
                COMMAND=(bootc update)
            fi
            UPD_TITLE="Updating system..."
        ;;
        *)
            echo "E: What are you trying to do?? Update through Centrum!"
            return 1
        ;;
    esac
    # run bootc upgrade with administrative perms | take the output of the command and forward it except every line starts with # | render it in Zenity
    sudo -A "${COMMAND[@]}" 2>&1 | while IFS= read -r line; do echo "# $line"; done | zenity --progress --title="$UPD_TITLE" --pulsate --no-cancel
}

unlockFilesystem() {
    zenity --notification --text "$(sudo -A bootc usr-overlay)" || zenity --error --text="Failed to send usr-overlay request. This can be due to an authentication error, or an issue with bootc itself."
}

#factoryReset() {
#    if zenity --question --text="Reset your $NAME installation to factory settings? This will create a fresh new installation state while preserving the old one (you can still roll back to it). Your system will reboot afterwards."; then
#        factoryReset.reset
#    else
#        exit 1
#    fi
#}

#factoryReset.reset() {
#    sudo bootc install reset --experimental --apply 2>&1 | while IFS= read -r line; do echo "# $line"; done | zenity --progress --title="Resetting system..." --pulsate
#}

settingsReset() {
    if zenity --question --title "Reset all settings?" --text="Your personal files and apps remain untouched.\nPlease make sure to save all your work before doing this, because this action will log you out without confirmation afterwards."; then
        settingsReset.reset
    else
        exit 1
    fi
}

settingsReset.reset() {
    dconf reset -f / 2>&1 | while IFS= read -r line; do echo "# $line"; done | zenity --progress --title="Resetting settings... (dconf reset -f /)" --pulsate --no-cancel || return 1
    gnome-session-quit --logout --no-prompt --force
}

dconfDump() {
    TARGET="$(zenity --file-selection --save --file-filter='*.ini' --filename='dconf-dump.ini')"
    if ! ERRMSG=$(dconf dump / > "$TARGET" 2>&1 | while IFS= read -r line; do echo "# $line"; done | zenity --progress --title="Backing up dconf registry..." --pulsate --auto-close --auto-kill); then
        zenity --error --title="Backup failed" --text="Could not back up dconf settings:\n\n$ERRMSG"
    fi
}

dconfRestore() {
    SOURCE="$(zenity --file-selection)"
    if ! ERRMSG=$(dconf load / < "$SOURCE" 2>&1 | while IFS= read -r line; do echo "# $line"; done | zenity --progress --title="Restoring dconf registry from backup..." --pulsate --auto-close --auto-kill); then
        zenity --error --title="Restore failed" --text="Could not restore dconf settings:\n\n$ERRMSG"
    fi
}

rollbackToggle() {
    zenity --notification --text "$(sudo -A bootc rollback)" || zenity --error --text="Failed to toggle a rollback. This can be due to an authentication error, or an issue with bootc itself."
}

main "$@"