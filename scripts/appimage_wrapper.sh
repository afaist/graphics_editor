#!/usr/bin/env bash
# Wrapper для graphics_editor AppImage
# Запускает приложение из AppImage.

# Fix for AppImage GIO/GVFS incompatibility
export GIO_USE_VFS=local
export GIO_EXTRA_MODULES=""

# APPDIR устанавливается AppImage runtime при монтировании.
# Если не установлен (AppImage распакован или не смонтировался),
# определяем путь относительно самого AppRun.
if [ -z "${APPDIR}" ]; then
    APPDIR="$(cd "$(dirname "$0")" && pwd)"
fi

# Запускаем приложение
exec "${APPDIR}/usr/bin/graphics_editor" "$@"
