#!/usr/bin/env bash
# Скрипт сборки AppImage для graphics_editor
# Usage: ./scripts/package_appimage.sh <build_dir> <output_dir> [version]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

BUILD_DIR="${1:?Usage: $0 <build_dir> <output_dir> [version]}"
OUTPUT_DIR="${2:?Usage: $0 <build_dir> <output_dir> [version]}"
VERSION="${3:-1.0.0}"

# Убираем префикс 'v', если он есть (v1.0.1 → 1.0.1)
VERSION="${VERSION#v}"
if [[ ! "${VERSION}" =~ ^[0-9A-Za-z.+~]+$ ]]; then
    echo "Ошибка: некорректная версия '${VERSION}'" >&2
    exit 1
fi

APP_NAME="graphics_editor"
ARCH="x86_64"

TMP_DIR="$(mktemp -d)"
STAGING_DIR="$(mktemp -d)"
cleanup() { rm -rf "${TMP_DIR}" "${STAGING_DIR}"; }
trap cleanup EXIT

echo "=== Сборка AppImage ==="
echo "  Build dir : ${BUILD_DIR}"
echo "  Output dir: ${OUTPUT_DIR}"
echo "  Version   : ${VERSION}"
echo "  Arch      : ${ARCH}"

# --- Проверка входных файлов ---
for f in \
    "${BUILD_DIR}/${APP_NAME}" \
    "graphics_editor.desktop" \
    "icons/${APP_NAME}.svg" \
    "${SCRIPT_DIR}/appimage_wrapper.sh"; do
    if [ ! -e "${f}" ]; then
        echo "Ошибка: не найден файл '${f}' (запускайте из корня репозитория)" >&2
        exit 1
    fi
done

mkdir -p "${OUTPUT_DIR}"

# --- Скачиваем linuxdeploy ---
# Плагин appimage встроен в официальный linuxdeploy AppImage, отдельно его качать не нужно.
# Для воспроизводимости CI лучше зафиксировать конкретный релиз вместо continuous
# и проверять checksum: https://github.com/linuxdeploy/linuxdeploy/releases
LINUXDEPLOY_BIN="${TMP_DIR}/linuxdeploy-${ARCH}.AppImage"
echo "[1/4] Скачиваем linuxdeploy..."
curl -fsSL "https://github.com/linuxdeploy/linuxdeploy/releases/download/continuous/linuxdeploy-${ARCH}.AppImage" \
    -o "${LINUXDEPLOY_BIN}"
chmod +x "${LINUXDEPLOY_BIN}"

# --- Создаём временную структуру AppDir ---
echo "[2/4] Готовим AppDir..."
mkdir -p "${STAGING_DIR}/usr/bin"
mkdir -p "${STAGING_DIR}/usr/share/applications"
mkdir -p "${STAGING_DIR}/usr/share/icons/hicolor/scalable/apps"

# PyInstaller --onedir создаёт директорию build_dir/graphics_editor/
PYINSTALLER_DIR="${BUILD_DIR}/${APP_NAME}"
if [ ! -d "${PYINSTALLER_DIR}" ]; then
    echo "Ошибка: директория не найдена: ${PYINSTALLER_DIR}" >&2
    echo "   Проверьте, что PyInstaller собрал приложение:" >&2
    echo "     python -m PyInstaller --onedir --name ${APP_NAME} main.py" >&2
    exit 1
fi

cp -a "${PYINSTALLER_DIR}/." "${STAGING_DIR}/usr/bin/"

# Убедимся, что главный бинарь исполняемый и это валидный ELF
BIN_DST="${STAGING_DIR}/usr/bin/${APP_NAME}"
chmod +x "${BIN_DST}"
if ! file "${BIN_DST}" | grep -q "ELF"; then
    echo "Ошибка: '${BIN_DST}' не является валидным ELF-бинарём" >&2
    exit 1
fi

cp "graphics_editor.desktop" "${STAGING_DIR}/usr/share/applications/${APP_NAME}.desktop"
cp "icons/${APP_NAME}.svg" "${STAGING_DIR}/usr/share/icons/hicolor/scalable/apps/${APP_NAME}.svg"

# Wrapper как AppRun (точка входа): ставит GIO_USE_VFS=local до запуска приложения.
# Кладём ДО запуска linuxdeploy — он не перетирает существующий AppRun.
cp "${SCRIPT_DIR}/appimage_wrapper.sh" "${STAGING_DIR}/AppRun"
chmod +x "${STAGING_DIR}/AppRun"

# Иконка в корне AppDir для .DirIcon (appimagetool ищет PNG/XPM с именем из Icon=)
cp "icons/${APP_NAME}.svg" "${STAGING_DIR}/${APP_NAME}.svg"

# --- Собираем AppImage ---
echo "[3/4] Собираем AppImage..."
# Фиксим права — appimagetool требует минимум 0755 на AppDir
chmod -R a+rX "${STAGING_DIR}"
chmod a+rx "${STAGING_DIR}/AppRun"
(
    cd "${STAGING_DIR}"
    export APPIMAGE_EXTRACT_AND_RUN=1      # нужно в Docker/CI без FUSE, вне Docker безвредно
    export LINUXDEPLOY_OUTPUT_VERSION="${VERSION}"
    "${LINUXDEPLOY_BIN}" \
        --appdir "${STAGING_DIR}" \
        -e "${BIN_DST}" \
        -d "${STAGING_DIR}/usr/share/applications/${APP_NAME}.desktop" \
        -i "${STAGING_DIR}/usr/share/icons/hicolor/scalable/apps/${APP_NAME}.svg" \
        --output appimage
    # Если linuxdeploy протащит системные библиотеки, дублирующие то, что уже
    # упаковал PyInstaller в _internal, добавьте:
    #   --exclude-library "libpython*"
)

# --- Копируем результат ---
echo "[4/4] Копируем результат..."
APPIMAGE_FILE=""
for f in "${STAGING_DIR}"/*.AppImage; do
    [ -f "${f}" ] || continue
    APPIMAGE_FILE="${f}"
    break
done
if [ -z "${APPIMAGE_FILE}" ]; then
    echo "Ошибка: AppImage не найден в ${STAGING_DIR}" >&2
    ls -la "${STAGING_DIR}" >&2 || true
    exit 1
fi

DEB_OUT="${OUTPUT_DIR}/${APP_NAME}-${VERSION}-${ARCH}.AppImage"
mv "${APPIMAGE_FILE}" "${DEB_OUT}"
chmod +x "${DEB_OUT}"

echo "✅ Готово: ${DEB_OUT}"
echo "   Размер: $(du -h "${DEB_OUT}" | cut -f1)"
