"""Interaktivni prikaz vzorčenja sinusnega signala in teorema o vzorčenju.

Uporaba v Jupyter zvezku:

    %matplotlib ipympl
    from vzorcenje import prikaz_vzorcenja
    prikaz = prikaz_vzorcenja()

Neposreden zagon (ukazna vrstica, IDE, dvoklik):

    python vzorcenje.py
    python vzorcenje.py --F 1000 --Fs 4000/3 --trajanje 0.02

Vrednosti vnesete v vnosni polji in potrdite s tipko Enter.
"""

import argparse
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.widgets import TextBox, CheckButtons

F_MAX = 20000      # največja dovoljena frekvenca signala [Hz]
FS_MAX = 200000    # največja dovoljena frekvenca vzorčenja [Hz]


def frekvenca_po_vzorcenju(F, Fs):
    """Vrne frekvenco signala po vzorčenju (upošteva prekrivanje oz. aliasing).

    Frekvenca F se preslika v osnovni pas [0, Fs/2]:
    F_a = |F - k*Fs|, kjer je k najbližje celo število razmerju F/Fs.
    """
    return abs(F - Fs * np.round(F / Fs))


def rekonstruiran_signal(t, F, Fs):
    """Signal, ki ga dobimo z idealno rekonstrukcijo (nizkoprepustni filter z mejo Fs/2).

    Ker je F = k*Fs + d, velja sin(2*pi*F*n/Fs) = sin(2*pi*d*n/Fs). Rekonstruiran
    signal je zato sinus s frekvenco |d| = F_a; predznak d določa njegovo fazo
    (negativen d pomeni obrnjen predznak sinusa).
    """
    d = F - Fs * np.round(F / Fs)
    return np.sin(2 * np.pi * d * t)


def preberi_frekvenco(besedilo):
    """Pretvori vnos v število. Dovoljeni so tudi decimalna vejica in ulomek, npr. 4000/3."""
    besedilo = besedilo.strip().replace(',', '.')
    if '/' in besedilo:
        stevec, imenovalec = besedilo.split('/', 1)
        return float(stevec) / float(imenovalec)
    return float(besedilo)


def prikaz_vzorcenja(F=1000.0, Fs=8000.0, trajanje=0.01):
    """Nariše interaktivni prikaz vzorčenja.

    F        ... začetna frekvenca sinusnega signala [Hz]
    Fs       ... začetna frekvenca vzorčenja [Hz]
    trajanje ... prikazan časovni interval [s]

    Vrednosti vnesete v vnosni polji in potrdite s tipko Enter.
    Funkcija vrne slovar z gradniki; v Jupytru ga shranite v spremenljivko,
    sicer vnosni polji ne delujeta.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.27)

    # "zvezni" signal ponazorimo z zelo gostim vzorčenjem
    t_zvezni = np.linspace(0, trajanje, 5000)

    crta_zvezni, = ax.plot([], [], color='tab:blue', lw=1.5, label='zvezni signal $x_a(t)$')
    crta_povezani, = ax.plot([], [], color='tab:red', lw=1.5, label='povezani vzorci')
    crta_rekon, = ax.plot([], [], color='tab:green', lw=2, label='rekonstruiran signal ($F_a$)')
    stebri = ax.vlines([], [], [], color='tab:orange', lw=1)
    tocke, = ax.plot([], [], 'o', color='tab:orange', ms=6, label='vzorci $x(n)$')

    ax.set_xlim(0, trajanje * 1000)
    ax.set_ylim(-1.3, 1.3)
    ax.set_xlabel('Čas [ms]')
    ax.set_ylabel('Amplituda')
    ax.axhline(0, color='gray', lw=0.5)
    ax.grid(alpha=0.3)
    ax.legend(loc='lower right', bbox_to_anchor=(1.0, 1.0), ncol=4, fontsize=9, frameon=False)

    besedilo = fig.text(0.08, 0.85, '', fontsize=11, family='monospace', va='bottom')

    # gradniki
    ax_F = fig.add_axes([0.30, 0.13, 0.20, 0.05])
    ax_Fs = fig.add_axes([0.30, 0.05, 0.20, 0.05])
    ax_chk = fig.add_axes([0.74, 0.03, 0.24, 0.17])

    vrednosti = {'F': float(F), 'Fs': float(Fs)}
    polje_F = TextBox(ax_F, 'Frekvenca signala F [Hz] ', initial=f'{F:g}')
    polje_Fs = TextBox(ax_Fs, 'Frekvenca vzorčenja Fs [Hz] ', initial=f'{Fs:g}')
    stikalo = CheckButtons(ax_chk, ['povezani vzorci', 'rekonstruiran\nsignal (F_a)'], [True, True])
    napaka = fig.text(0.52, 0.09, '', fontsize=10, color='darkred', va='center')

    def nastavi(kljuc, polje, najvec):
        def potrdi(vnos):
            try:
                vrednost = preberi_frekvenco(vnos)
                if not 0 < vrednost <= najvec:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                napaka.set_text(f'Neveljaven vnos za {kljuc}: vnesite\nštevilo med 0 in {najvec:g} Hz.')
                polje.set_val(f'{vrednosti[kljuc]:g}')  # povrne zadnjo veljavno vrednost
                return
            napaka.set_text('')
            if vrednost != vrednosti[kljuc]:
                vrednosti[kljuc] = vrednost
                osvezi()
        return potrdi

    def osvezi(_=None):
        F = vrednosti['F']
        Fs = vrednosti['Fs']

        x_zvezni = np.sin(2 * np.pi * F * t_zvezni)
        t_n = np.arange(0, trajanje + 1e-12, 1 / Fs)
        x_n = np.sin(2 * np.pi * F * t_n)

        crta_zvezni.set_data(t_zvezni * 1000, x_zvezni)
        tocke.set_data(t_n * 1000, x_n)
        stebri.set_segments([[(t * 1000, 0), (t * 1000, x)] for t, x in zip(t_n, x_n)])
        crta_povezani.set_data(t_n * 1000, x_n)
        crta_povezani.set_visible(stikalo.get_status()[0])
        crta_rekon.set_data(t_zvezni * 1000, rekonstruiran_signal(t_zvezni, F, Fs))
        crta_rekon.set_visible(stikalo.get_status()[1])

        F_a = frekvenca_po_vzorcenju(F, Fs)
        if Fs > 2 * F:
            pogoj = 'Fs > 2F  -> teorem o vzorčenju je izpolnjen'
            barva = 'darkgreen'
        else:
            pogoj = 'Fs <= 2F -> prekrivanje (aliasing)!'
            barva = 'darkred'
        besedilo.set_text(
            f'Frekvenca signala:           F   = {F:8.1f} Hz\n'
            f'Frekvenca vzorčenja:         Fs  = {Fs:8.1f} Hz   (Fs/2 = {Fs / 2:.1f} Hz)\n'
            f'Frekvenca po vzorčenju:      F_a = {F_a:8.1f} Hz\n'
            f'{pogoj}'
        )
        besedilo.set_color(barva)
        fig.canvas.draw_idle()

    polje_F.on_submit(nastavi('F', polje_F, F_MAX))
    polje_Fs.on_submit(nastavi('Fs', polje_Fs, FS_MAX))
    stikalo.on_clicked(osvezi)
    osvezi()

    return {'fig': fig, 'polje_F': polje_F, 'polje_Fs': polje_Fs, 'stikalo': stikalo}


def zagotovi_interaktivni_vmesnik():
    """Če je nastavljen neinteraktiven prikaz (npr. 'Agg' ali statični grafi v IDE),
    poskusi preklopiti na enega od interaktivnih grafičnih vmesnikov."""
    trenutni = matplotlib.get_backend().lower()
    neinteraktivni = ('agg', 'pdf', 'ps', 'svg', 'cairo', 'template', 'inline')
    if not any(ime in trenutni for ime in neinteraktivni):
        return
    for kandidat in ('macosx', 'QtAgg', 'TkAgg', 'GTK4Agg', 'GTK3Agg', 'WXAgg'):
        try:
            plt.switch_backend(kandidat)
            return
        except Exception:
            continue
    print('Opozorilo: interaktivni grafični vmesnik ni na voljo, vnosni polji ne bosta delovali.')


def main():
    parser = argparse.ArgumentParser(description='Interaktivni prikaz vzorčenja sinusnega signala.')
    parser.add_argument('--F', default='1000', help='frekvenca signala [Hz] (privzeto 1000)')
    parser.add_argument('--Fs', default='8000', help='frekvenca vzorčenja [Hz], dovoljen je ulomek, npr. 4000/3 (privzeto 8000)')
    parser.add_argument('--trajanje', type=float, default=0.01, help='prikazan časovni interval [s] (privzeto 0.01)')
    args = parser.parse_args()

    try:
        F = preberi_frekvenco(args.F)
        Fs = preberi_frekvenco(args.Fs)
        if not (0 < F <= F_MAX and 0 < Fs <= FS_MAX and args.trajanje > 0):
            raise ValueError
    except (ValueError, ZeroDivisionError):
        parser.error(f'F mora biti med 0 in {F_MAX} Hz, Fs med 0 in {FS_MAX} Hz, trajanje pa pozitivno.')

    zagotovi_interaktivni_vmesnik()
    prikaz = prikaz_vzorcenja(F, Fs, args.trajanje)  # noqa: F841 (referenca ohrani gradnike živi)
    plt.show()


if __name__ == '__main__':
    main()
