import 'pianta.dart';

/// Una delle piante di Lorenzo, come definita in schema/lorenzo.schema.json.
/// Non parla di cura ma della storia della pianta e delle emozioni di
/// Lorenzo; per la cura rimanda alla scheda botanica, se c'è.
class PiantaLorenzo implements Scheda {
  const PiantaLorenzo({
    required this.id,
    required this.nome,
    required this.racconto,
    required this.immagini,
    required this.aggiornato,
    this.nomeScientifico,
    this.etichetta,
    this.inRisalto,
    this.scheda,
  });

  @override
  final String id;
  final String nome;
  final String? nomeScientifico;

  /// Riga breve in evidenza, es. "La coltivo dal 2026".
  final String? etichetta;

  /// Storia ed emozioni; una riga vuota separa i paragrafi.
  final String racconto;
  final String? inRisalto;

  /// id della scheda botanica collegata.
  final String? scheda;

  /// Foto in assets/lorenzo/, nell'ordine in cui scorrono.
  final List<Immagine> immagini;
  @override
  final String aggiornato;

  List<String> get paragrafi => racconto
      .split(RegExp(r'\n\s*\n'))
      .map((p) => p.trim())
      .where((p) => p.isNotEmpty)
      .toList();

  static String asset(Immagine foto) => 'assets/lorenzo/${foto.file}';

  factory PiantaLorenzo.fromJson(Map<String, dynamic> j) => PiantaLorenzo(
    id: j['id'] as String,
    nome: j['nome'] as String,
    nomeScientifico: j['nome_scientifico'] as String?,
    etichetta: j['etichetta'] as String?,
    racconto: j['racconto'] as String,
    inRisalto: j['in_risalto'] as String?,
    scheda: j['scheda'] as String?,
    immagini: ((j['immagini'] as List?) ?? const [])
        .map((i) => Immagine.fromJson(i as Map<String, dynamic>))
        .toList(),
    aggiornato: j['aggiornato'] as String,
  );
}
