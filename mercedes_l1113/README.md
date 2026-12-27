# Mercedes-Benz L-1113 (v0.1.1, ainda não testado no jogo)

Cavalo 4x2 modelado do zero para o ETS2 1.58 ou mais novo.

- `modelo.py`: gera o modelo (`.blend`, `.glb` e, com `--render`, as imagens)
- `mercedes_l1113.blend`: modelo editável
- `exportar_scs.py`: gera `mod_fonte/` (formato intermediário da SCS e definições)
- `validar.py`: confere os arquivos de `mod_fonte/`
- `converter.sh`: converte e empacota o `.scs`

## Gerar o mod

Precisa de Python 3.13 com `bpy` (`pip install bpy==5.3.1`), Wine e o
[SCS Conversion Tools 2.21](https://modding.scssoft.com/wiki/Documentation/Tools/Conversion_Tools).

    python modelo.py . --render
    python exportar_scs.py
    python validar.py mod_fonte
    ./converter.sh /caminho/do/conversion_tools 0.1.1

Copie o `.scs` gerado para `Documentos/Euro Truck Simulator 2/mod/`.

## Falta fazer

Sons, painel, volante e limpadores animados, retrovisores funcionais, texturas e LODs.
