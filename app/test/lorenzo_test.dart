import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:piantalapp/dati/archivio_piante.dart';
import 'package:piantalapp/main.dart';
import 'package:piantalapp/schermate/lorenzo.dart';

void main() {
  test('legge le piante di Lorenzo dal pacchetto', () {
    final pacchetto = File('assets/piante.json').readAsStringSync();
    final piante = leggiLorenzo(pacchetto)!;
    expect(piante.map((p) => p.id), containsAll(['vriesea', 'anthurium']));
    for (final p in piante) {
      expect(p.immagini, isNotEmpty);
      expect(p.paragrafi, isNotEmpty);
      for (final foto in p.immagini) {
        expect(File('assets/lorenzo/${foto.file}').existsSync(), isTrue);
        expect(foto.credito, 'Foto: Lorenzo Callegari, CC BY-SA 4.0');
      }
    }
    // I pacchetti precedenti alla sezione non hanno la voce.
    expect(leggiLorenzo('{"schema_version": 1, "piante": []}'), isEmpty);
  });

  testWidgets('apre la sezione, la scheda e fa scorrere le foto', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(1080, 2400);
    tester.view.devicePixelRatio = 2.5;
    addTearDown(tester.view.reset);
    final cartella = Directory.systemTemp.createTempSync('piantalapp');
    final archivio = ArchivioPiante(
      client: MockClient((_) async => http.Response('', 404)),
      cartella: () async => cartella,
    );
    await tester.pumpWidget(PiantalApp(archivio: archivio));
    await tester.runAsync(archivio.carica);
    await tester.pumpAndSettle();

    await tester.tap(find.text('Le piante di Lorenzo'));
    await tester.pumpAndSettle();
    expect(find.text('Agave'), findsOneWidget);
    // Una volta aperta la sezione, il pulsante non pulsa più.
    await tester.runAsync(() => Future<void>.delayed(Duration.zero));
    expect(await tester.runAsync(archivio.lorenzoVisto), isTrue);

    await tester.scrollUntilVisible(
      find.text('Vriesea'),
      300,
      scrollable: find.byType(Scrollable).first,
    );
    // L'ultima pianta può finire sotto la barra in basso: la porta più su.
    await tester.drag(find.byType(Scrollable).first, const Offset(0, -300));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Vriesea'));
    await tester.pumpAndSettle();
    expect(find.text('Regalo di Francesca'), findsOneWidget);
    expect(find.textContaining('Francesca'), findsWidgets);
    expect(find.text('1 / 2'), findsOneWidget);
    expect(find.text('Foto: Lorenzo Callegari, CC BY-SA 4.0'), findsOneWidget);

    await tester.tap(find.bySemanticsLabel('Foto 2 di 2'));
    await tester.pumpAndSettle();
    expect(find.text('2 / 2'), findsOneWidget);

    // Sul computer: clic sul contatore o sulle frecce.
    await tester.tap(find.text('2 / 2'));
    await tester.pumpAndSettle();
    expect(find.text('1 / 2'), findsOneWidget);
    await tester.tap(find.byTooltip('Foto successiva'));
    await tester.pumpAndSettle();
    expect(find.text('2 / 2'), findsOneWidget);
  });

  testWidgets(
    'su uno schermo stretto il pulsante della scheda botanica va a capo',
    (tester) async {
      tester.view.physicalSize = const Size(300, 1800);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      final pacchetto = File('assets/piante.json').readAsStringSync();
      final anthurium = leggiLorenzo(pacchetto)!
          .firstWhere((p) => p.id == 'anthurium');
      await tester.pumpWidget(
        MaterialApp(
          home: MediaQuery(
            data: const MediaQueryData(
              size: Size(300, 1800),
              textScaler: TextScaler.linear(1.6),
            ),
            child: SchedaLorenzo(
              pianta: anthurium,
              botaniche: leggiPacchetto(pacchetto)!,
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await tester.scrollUntilVisible(
        find.text('Come si cura: scheda botanica'),
        200,
        scrollable: find
            .byWidgetPredicate(
              (w) => w is Scrollable && w.axisDirection == AxisDirection.down,
            )
            .first,
      );
      // Nessun testo tagliato: un overflow farebbe fallire il test.
      expect(tester.takeException(), isNull);
      expect(find.text('Come si cura: scheda botanica'), findsOneWidget);
    },
  );
}
