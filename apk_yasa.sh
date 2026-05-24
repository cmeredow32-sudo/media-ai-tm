#!/bin/bash
echo "=== APK ÝASAMAK PROSESI BAŞLANDY ==="

echo "[1/3] Çevre sazlamalary we kitaphanalar düzeldilýär..."
export CFLAGS="-I$PREFIX/include"
export LDFLAGS="-L$PREFIX/lib"

# Buildozer-iň Linux barlaýan ýerini doly aldamak
mkdir -p build-tools
echo '#!/bin/sh' > build-tools/sudo
echo '"$@"' >> build-tools/sudo
chmod +x build-tools/sudo
export PATH="$(pwd)/build-tools:$PATH"

echo "[2/3] Sazlamalar barlanylýar..."
if [ ! -f buildozer.spec ]; then
    buildozer init
fi

echo "[3/3] Buildozer APK ýygnamaga başlaýar..."
buildozer -v android debug
