#!/bin/bash
# Converte mod_fonte/ com o SCS Conversion Tools (via Wine) e empacota o .scs
# Uso: ./converter.sh PASTA_DO_CONVERSION_TOOLS [versao]
set -eo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; CT="$(cd "${1:?informe a pasta do SCS Conversion Tools}" && pwd)"; VER="${2:-0.1}"
WINE="$(ls /usr/lib/wine/wine64 2>/dev/null || command -v wine64 || command -v wine)"
rm -rf "$CT/l1113" "$CT/rsrc/l1113"; cp -r "$AQUI/mod_fonte" "$CT/l1113"; echo l1113 > "$CT/extra_mount.txt"
rm -f "$CT/mass_convert.log"; cd "$CT/bin/win_x64"
# ambiente limpo: com muitas variaveis o Wine 9 falhou com "free(): invalid pointer"
env -i PATH=/usr/bin:/bin HOME="$HOME" WINEPREFIX="${WINEPREFIX:-$HOME/.wine-scs}" WINEDEBUG=-all "$WINE" cmd /c _convert.bat </dev/null | tail -3
if grep -E 'ERROR|WARNING' "$CT/mass_convert.log"; then echo 'conversao com problemas: nada foi empacotado'; exit 1; fi
python3 - "$CT/rsrc/l1113/@cache" "$AQUI/mercedes_l1113_v$VER.scs" <<'P'
import sys,os,zipfile
src,out=sys.argv[1:]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for d,_,fs in os.walk(src):
        for f in sorted(fs): p=os.path.join(d,f); z.write(p,os.path.relpath(p,src))
    print(out,len(z.namelist()),'arquivos')
P
