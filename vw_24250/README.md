# VW Constellation 24.250 "Bob" (v0.2.1, ainda não testado no jogo)

Truck 6x2 modelado do zero, adaptado como cavalo com quinta roda para pegar os
fretes normais do ETS2 1.58 ou mais novo. É vendido na concessionária MAN, porque
o jogo base não tem Volkswagen. As medidas são aproximadas.

## Gerar o mod

Precisa de Python 3.13 com `bpy` (`pip install bpy==5.3.1`), Wine e o
[SCS Conversion Tools 2.21](https://modding.scssoft.com/wiki/Documentation/Tools/Conversion_Tools).

    python modelo.py                          # modela e assa as texturas (cerca de 3 min)
    python modelo.py --so-render --render=frente34,lateral
    python exportar_scs.py
    python ../comum/validar.py mod_fonte
    ../comum/converter.sh . /caminho/do/conversion_tools 0.2.1

Para refazer só algumas texturas: `python modelo.py --assar=cabine,interior`.

## Falta fazer

Sons, painel, volante e limpadores animados, retrovisores funcionais, LODs e carroceria.
