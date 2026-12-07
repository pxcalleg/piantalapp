import 'dart:ui' show PointerDeviceKind;

import 'package:flutter/material.dart';

import '../modello/pianta.dart';
import '../modello/pianta_lorenzo.dart';
import 'foto.dart';
import 'griglia.dart';
import 'scheda_pianta.dart';
import 'testata.dart';

/// Colore terracotta, come un vaso: distingue la sezione dal verde del resto
/// dell'app.
const coloreLorenzo = Color(0xFFA54B26);

/// Tema della sezione: gli stessi componenti dell'app, ma in terracotta.
ThemeData temaLorenzo(ThemeData base) => base.copyWith(
  colorScheme: ColorScheme.fromSeed(
    seedColor: coloreLorenzo,
    brightness: base.brightness,
    dynamicSchemeVariant: DynamicSchemeVariant.fidelity,
  ),
);

const titoloLorenzo = 'Le piante di Lorenzo';

/// Voce centrale della barra in basso: un pulsante rotondo in terracotta che
/// sporge un po' sopra la barra. Finché la sezione non è stata aperta fa
/// qualche "onda" leggera a ogni avvio dell'app.
class PulsanteLorenzo extends StatefulWidget {
  const PulsanteLorenzo({
    super.key,
    required this.selezionato,
    required this.pulsa,
    required this.onTap,
  });

  final bool selezionato;
  final bool pulsa;
  final VoidCallback onTap;

  /// Quante onde fa a ogni avvio: poche, per non disturbare.
  static const onde = 5;

  @override
  State<PulsanteLorenzo> createState() => _PulsanteLorenzoState();
}

class _PulsanteLorenzoState extends State<PulsanteLorenzo>
    with SingleTickerProviderStateMixin {
  late final _onda = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1600),
  );

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _aggiornaOnda();
  }

  @override
  void didUpdateWidget(PulsanteLorenzo vecchio) {
    super.didUpdateWidget(vecchio);
    _aggiornaOnda();
  }

  void _aggiornaOnda() {
    final ferma = MediaQuery.disableAnimationsOf(context);
    if (widget.pulsa && !ferma) {
      if (!_onda.isAnimating && _onda.value == 0) {
        _onda.repeat(count: PulsanteLorenzo.onde);
      }
    } else {
      _onda
        ..stop()
        ..value = 0;
    }
  }

  @override
  void dispose() {
    _onda.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final tema = temaLorenzo(Theme.of(context));
    final colori = tema.colorScheme;
    const diametro = 56.0;
    return SizedBox.expand(
      child: Semantics(
        button: true,
        selected: widget.selezionato,
        label: titoloLorenzo,
        onTap: widget.onTap,
        excludeSemantics: true,
        child: GestureDetector(
          behavior: HitTestBehavior.opaque,
          onTap: widget.onTap,
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              // Sporge sopra la barra come nel mockup scelto (variante A).
              Transform.translate(
                offset: const Offset(0, -14),
                child: SizedBox(
                  width: diametro,
                  height: diametro,
                  child: Stack(
                    clipBehavior: Clip.none,
                    alignment: Alignment.center,
                    children: [
                      for (final ritardo in const [0.0, 0.5])
                        AnimatedBuilder(
                          animation: _onda,
                          builder: (context, _) {
                            if (!_onda.isAnimating) {
                              return const SizedBox.shrink();
                            }
                            final t = (_onda.value + ritardo) % 1;
                            return Transform.scale(
                              scale: 1 + 0.75 * t,
                              child: Container(
                                width: diametro,
                                height: diametro,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: colori.primary.withValues(
                                    alpha: 0.55 * (1 - t),
                                  ),
                                ),
                              ),
                            );
                          },
                        ),
                      Container(
                        width: diametro,
                        height: diametro,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          color: colori.primary,
                          border: Border.all(
                            color: Theme.of(context)
                                .colorScheme
                                .surfaceContainer,
                            width: 4,
                          ),
                          boxShadow: const [
                            BoxShadow(
                              color: Color(0x40380D00),
                              blurRadius: 10,
                              offset: Offset(0, 4),
                            ),
                          ],
                        ),
                        child: Icon(
                          widget.selezionato ? Icons.eco : Icons.eco_outlined,
                          color: colori.onPrimary,
                          size: 28,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              Transform.translate(
                offset: const Offset(0, -8),
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(
                    titoloLorenzo,
                    maxLines: 1,
                    style: Theme.of(context).textTheme.labelMedium?.copyWith(
                      color: colori.primary,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Elenco delle piante di Lorenzo, con una testata in terracotta.
class ElencoLorenzo extends StatelessWidget {
  const ElencoLorenzo({
    super.key,
    required this.piante,
    required this.botaniche,
  });

  final List<PiantaLorenzo> piante;

  /// Le schede botaniche, per il collegamento "Come si cura".
  final List<Pianta> botaniche;

  @override
  Widget build(BuildContext context) {
    final tema = temaLorenzo(Theme.of(context));
    final ordinate = [...piante]..sort((a, b) => a.nome.compareTo(b.nome));
    final largo = MediaQuery.sizeOf(context).width >= larghezzaGriglia;
    Widget riga(BuildContext context, int i) => _RigaLorenzo(
      pianta: ordinate[i],
      botaniche: botaniche,
      inGriglia: largo,
    );
    return Theme(
      data: tema,
      child: ColoredBox(
        color: tema.colorScheme.surface,
        child: CustomScrollView(
          slivers: [
            SliverToBoxAdapter(child: _Intestazione(quante: ordinate.length)),
            if (ordinate.isEmpty)
              const SliverFillRemaining(
                hasScrollBody: false,
                child: Center(child: Text('Le piante arriveranno presto.')),
              )
            else if (largo)
              grigliaSchede(context, quante: ordinate.length, scheda: riga)
            else
              SliverList.builder(itemCount: ordinate.length, itemBuilder: riga),
            const SliverToBoxAdapter(child: SizedBox(height: 24)),
          ],
        ),
      ),
    );
  }
}

class _Intestazione extends StatelessWidget {
  const _Intestazione({required this.quante});

  final int quante;

  @override
  Widget build(BuildContext context) {
    final tema = Theme.of(context);
    final colori = tema.colorScheme;
    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.fromLTRB(20, 20, 20, 22),
      decoration: BoxDecoration(
        color: colori.primary,
        borderRadius: const BorderRadius.vertical(bottom: Radius.circular(28)),
      ),
      child: Row(
        children: [
          CircleAvatar(
            radius: 28,
            backgroundColor: colori.primaryContainer,
            foregroundColor: colori.onPrimaryContainer,
            child: const Text(
              'LC',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700),
            ),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  titoloLorenzo,
                  style: tema.textTheme.headlineSmall?.copyWith(
                    color: colori.onPrimary,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Le piante che coltivo davvero, la loro storia e cosa mi '
                  'fanno provare.',
                  style: tema.textTheme.bodyMedium?.copyWith(
                    color: colori.onPrimary,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _RigaLorenzo extends StatelessWidget {
  const _RigaLorenzo({
    required this.pianta,
    required this.botaniche,
    this.inGriglia = false,
  });

  final PiantaLorenzo pianta;
  final List<Pianta> botaniche;
  final bool inGriglia;

  @override
  Widget build(BuildContext context) {
    final tema = Theme.of(context);
    final foto = pianta.immagini.length;
    return Padding(
      padding: inGriglia
          ? EdgeInsets.zero
          : const EdgeInsets.fromLTRB(16, 6, 16, 6),
      child: Card(
        margin: EdgeInsets.zero,
        clipBehavior: Clip.antiAlias,
        elevation: 0,
        color: tema.colorScheme.surfaceContainerLow,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        child: InkWell(
          onTap: () => Navigator.of(context).push(
            MaterialPageRoute(
              builder: (_) =>
                  SchedaLorenzo(pianta: pianta, botaniche: botaniche),
            ),
          ),
          child: Row(
            children: [
              SizedBox(
                width: 96,
                height: 96,
                child: _FotoLorenzo(foto: pianta.immagini.firstOrNull),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 10),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(pianta.nome, style: tema.textTheme.titleMedium),
                      const SizedBox(height: 6),
                      Wrap(
                        spacing: 8,
                        runSpacing: 4,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          Text(
                            foto == 1 ? '1 foto' : '$foto foto',
                            style: tema.textTheme.bodySmall?.copyWith(
                              color: tema.colorScheme.onSurfaceVariant,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const Padding(
                padding: EdgeInsets.only(right: 12),
                child: Icon(Icons.chevron_right),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _Etichetta extends StatelessWidget {
  const _Etichetta(this.testo);

  final String testo;

  @override
  Widget build(BuildContext context) {
    final tema = Theme.of(context);
    return DecoratedBox(
      decoration: BoxDecoration(
        color: tema.colorScheme.primaryContainer,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
        child: Text(
          testo,
          style: tema.textTheme.labelMedium?.copyWith(
            color: tema.colorScheme.onPrimaryContainer,
            fontWeight: FontWeight.w700,
          ),
        ),
      ),
    );
  }
}

/// Foto inclusa nell'app, o la copia online se la pianta è arrivata con un
/// aggiornamento delle schede.
class _FotoLorenzo extends StatelessWidget {
  const _FotoLorenzo({required this.foto, this.descrizione});

  final Immagine? foto;
  final String? descrizione;

  @override
  Widget build(BuildContext context) {
    final foto = this.foto;
    final colori = Theme.of(context).colorScheme;
    final segnaposto = ColoredBox(
      color: colori.primaryContainer,
      child: Center(child: Icon(Icons.eco, color: colori.onPrimaryContainer)),
    );
    if (foto == null) return segnaposto;
    return Image.asset(
      PiantaLorenzo.asset(foto),
      fit: BoxFit.cover,
      semanticLabel: descrizione,
      errorBuilder: (context, _, _) => Image.network(
        foto.anteprima,
        fit: BoxFit.cover,
        semanticLabel: descrizione,
        errorBuilder: (context, _, _) => segnaposto,
      ),
    );
  }
}

/// Scheda personale: foto che scorrono con i pallini sotto, poi il racconto.
class SchedaLorenzo extends StatelessWidget {
  const SchedaLorenzo({
    super.key,
    required this.pianta,
    this.botaniche = const [],
  });

  final PiantaLorenzo pianta;
  final List<Pianta> botaniche;

  @override
  Widget build(BuildContext context) {
    final tema = temaLorenzo(Theme.of(context));
    final p = pianta;
    final etichetta = p.etichetta;
    final inRisalto = p.inRisalto;
    final nomeScientifico = p.nomeScientifico;
    final botanica = botaniche.where((b) => b.id == p.scheda).firstOrNull;
    return Theme(
      data: tema,
      child: Scaffold(
        appBar: AppBar(title: Testata(sottotitolo: p.nome)),
        body: Align(
          alignment: Alignment.topCenter,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: ListView(
              // Sotto c'è anche lo spazio della barra di sistema del telefono:
              // senza, il pulsante della scheda botanica finisce sotto la
              // barra e sembra tagliato.
              padding: EdgeInsets.only(
                bottom: 32 + MediaQuery.paddingOf(context).bottom,
              ),
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
                  child: CaroselloFoto(foto: p.immagini, nome: p.nome),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 16, 20, 0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        p.nome,
                        style: tema.textTheme.headlineMedium?.copyWith(
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      if (nomeScientifico != null &&
                          nomeScientifico != p.nome) ...[
                        const SizedBox(height: 2),
                        Text(
                          nomeScientifico,
                          style: tema.textTheme.titleSmall?.copyWith(
                            fontStyle: FontStyle.italic,
                            color: tema.colorScheme.onSurfaceVariant,
                          ),
                        ),
                      ],
                      if (etichetta != null) ...[
                        const SizedBox(height: 12),
                        _Etichetta(etichetta),
                      ],
                      const SizedBox(height: 20),
                      for (final paragrafo in p.paragrafi) ...[
                        Text(
                          paragrafo,
                          style: tema.textTheme.bodyLarge?.copyWith(
                            height: 1.55,
                          ),
                        ),
                        const SizedBox(height: 12),
                      ],
                      if (inRisalto != null) ...[
                        const SizedBox(height: 4),
                        Container(
                          width: double.infinity,
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: tema.colorScheme.primaryContainer,
                            borderRadius: BorderRadius.circular(16),
                          ),
                          child: Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Icon(
                                Icons.format_quote,
                                color: tema.colorScheme.onPrimaryContainer,
                              ),
                              const SizedBox(width: 10),
                              Expanded(
                                child: Text(
                                  inRisalto,
                                  style: tema.textTheme.titleMedium?.copyWith(
                                    fontStyle: FontStyle.italic,
                                    color: tema.colorScheme.onPrimaryContainer,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                      if (botanica != null) ...[
                        const SizedBox(height: 24),
                        Theme(
                          data: Theme.of(context),
                          child: Builder(
                            builder: (context) => FilledButton.tonalIcon(
                              onPressed: () => Navigator.of(context).push(
                                MaterialPageRoute(
                                  builder: (_) =>
                                      SchedaPianta(pianta: botanica),
                                ),
                              ),
                              icon: const Icon(Icons.local_florist_outlined),
                              label: const Text(
                                'Come si cura: scheda botanica',
                              ),
                            ),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Foto che scorrono col dito (o col mouse), con i pallini sotto che dicono
/// quante sono e a quale si è arrivati. Toccando un pallino si va a quella
/// foto.
class CaroselloFoto extends StatefulWidget {
  const CaroselloFoto({super.key, required this.foto, required this.nome});

  final List<Immagine> foto;
  final String nome;

  @override
  State<CaroselloFoto> createState() => _CaroselloFotoState();
}

class _CaroselloFotoState extends State<CaroselloFoto> {
  final _pagine = PageController();
  int _attuale = 0;

  @override
  void dispose() {
    _pagine.dispose();
    super.dispose();
  }

  void _vai(int i) => _pagine.animateToPage(
    i,
    duration: const Duration(milliseconds: 300),
    curve: Curves.easeOut,
  );

  @override
  Widget build(BuildContext context) {
    final tema = Theme.of(context);
    final colori = tema.colorScheme;
    final foto = widget.foto;
    final quante = foto.length;
    // Sul computer la foto non deve occupare tutto lo schermo.
    final altezzaMassima = MediaQuery.sizeOf(context).height * 0.62;
    return Column(
      children: [
        ConstrainedBox(
          constraints: BoxConstraints(maxHeight: altezzaMassima),
          child: AspectRatio(
            aspectRatio: 3 / 4,
            child: ClipRRect(
              borderRadius: BorderRadius.circular(24),
              child: Stack(
                children: [
                  ScrollConfiguration(
                    // Sul computer le foto si trascinano anche col mouse.
                    behavior: ScrollConfiguration.of(context).copyWith(
                      dragDevices: {
                        PointerDeviceKind.touch,
                        PointerDeviceKind.mouse,
                        PointerDeviceKind.trackpad,
                      },
                    ),
                    child: PageView.builder(
                      controller: _pagine,
                      itemCount: quante,
                      onPageChanged: (i) => setState(() => _attuale = i),
                      itemBuilder: (context, i) => _FotoLorenzo(
                        foto: foto[i],
                        descrizione: '${widget.nome}, foto ${i + 1} di $quante',
                      ),
                    ),
                  ),
                  if (quante > 1) ...[
                    // Sul computer non si scorre col dito: frecce ai lati e
                    // contatore cliccabile per passare alla foto successiva.
                    Positioned(
                      left: 8,
                      top: 0,
                      bottom: 0,
                      child: Center(
                        child: _Freccia(
                          icona: Icons.chevron_left,
                          descrizione: 'Foto precedente',
                          onPressed: () =>
                              _vai((_attuale - 1 + quante) % quante),
                        ),
                      ),
                    ),
                    Positioned(
                      right: 8,
                      top: 0,
                      bottom: 0,
                      child: Center(
                        child: _Freccia(
                          icona: Icons.chevron_right,
                          descrizione: 'Foto successiva',
                          onPressed: () => _vai((_attuale + 1) % quante),
                        ),
                      ),
                    ),
                    Positioned(
                      right: 12,
                      bottom: 12,
                      child: Material(
                        color: Colors.black54,
                        borderRadius: BorderRadius.circular(10),
                        clipBehavior: Clip.antiAlias,
                        child: InkWell(
                          onTap: () => _vai((_attuale + 1) % quante),
                          child: Padding(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 12,
                              vertical: 8,
                            ),
                            child: Text(
                              '${_attuale + 1} / $quante',
                              semanticsLabel:
                                  'Foto ${_attuale + 1} di $quante, '
                                  'tocca per la successiva',
                              style: tema.textTheme.labelLarge?.copyWith(
                                color: Colors.white,
                              ),
                            ),
                          ),
                        ),
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ),
        if (quante > 1)
          Padding(
            padding: const EdgeInsets.only(top: 4),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                for (var i = 0; i < quante; i++)
                  Semantics(
                    button: true,
                    selected: i == _attuale,
                    label: 'Foto ${i + 1} di $quante',
                    excludeSemantics: true,
                    child: InkResponse(
                      onTap: () => _vai(i),
                      radius: 18,
                      child: SizedBox(
                        width: 32,
                        height: 32,
                        child: Center(
                          child: AnimatedContainer(
                            duration: const Duration(milliseconds: 200),
                            width: i == _attuale ? 22 : 8,
                            height: 8,
                            decoration: BoxDecoration(
                              color: i == _attuale
                                  ? colori.primary
                                  : colori.outlineVariant,
                              borderRadius: BorderRadius.circular(4),
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
        if (foto.isNotEmpty)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4),
            child: CreditoFoto(immagine: foto[_attuale]),
          ),
      ],
    );
  }
}

class _Freccia extends StatelessWidget {
  const _Freccia({
    required this.icona,
    required this.descrizione,
    required this.onPressed,
  });

  final IconData icona;
  final String descrizione;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => IconButton.filled(
    tooltip: descrizione,
    onPressed: onPressed,
    style: IconButton.styleFrom(
      backgroundColor: Colors.black45,
      foregroundColor: Colors.white,
    ),
    icon: Icon(icona),
  );
}
