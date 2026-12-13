# Formklassifisering med kamera på fischertechnik-fabrikken

Kode, modell og datasett fra fordypningsprosjektet *«Bildebehandling for læringsfabrikken»* (NTNU, Institutt for maskinteknikk og produksjon, høsten 2026), av Andreas Auran Smit.

Forstudien undersøker om et kamera kan brukes som sensor på fischertechnik-modellen «Indexed Line with two Machining Stations 24V» (96790) til å skille mellom sirkel, trekant og firkant på beltet. To metoder er prøvd: klassisk bildebehandling med OpenCV og objektdeteksjon med YOLO11n. Resultatet sendes til OpenPLC over Modbus TCP. Alt er beskrevet i rapporten, og forsøksnumrene under viser til kapittel 4 i den.

## Innhold

```
pi/          Skript som kjører på Raspberry Pi-en (bildeopptak, OpenCV, benchmark, Modbus)
pc/          Skript som kjører på PC-en med GPU (datasplitt, trening, test, eksport)
modell/      Ferdig trent YOLO-modell (best.pt og best.onnx) og treningsresultater
plc/         Testprogrammet i OpenPLC (strukturert tekst)
datasett/    Merket datasett (split_scenario) og metadata for originalbildene
```

## Raspberry Pi (`pi/`)

Testet på Raspberry Pi 4 med Raspberry Pi OS, Python 3.13 og OpenCV 4.10. Krever `opencv-python`, `numpy` og `pymodbus`, og `picamera2` for Pi-kameraet. PyTorch og Ultralytics trengs **ikke** på Pi-en (forsøk 5).

| Skript | Hva det gjør | Forsøk |
|---|---|---|
| `ta_bilde.py` | Tar bilder med Pi-kameraet (CSI) | 1 |
| `ta_bilde_usb.py` | Tar bilder med USB-kameraet (LifeCam Studio). Setter fokus og eksponering med `v4l2-ctl`, og kan ta en fokusserie (`--serie`) | 2 |
| `yolo_bilder.py` | Tar bildeserier til datasettet, navngitt etter figur og scenario, og fører `metadata.csv` | 3 |
| `shape_detection.py` | Klassisk formgjenkjenning med OpenCV: gråtone, Gauss-filter, Otsu-terskel, morfologi, konturer og klassifisering etter hjørner og sirkularitet | 1, 4–6 |
| `test_bilder.py` | Kjører `shape_detection.py` på mange bilder og lagrer resultat og CSV | 4 |
| `diagnose.py` | Lager en oversikt med original, maske og resultat for å finne ut hvor OpenCV feiler | 6 |
| `benchmark_pi.py` | Sammenligner OpenCV og YOLO (ONNX) på de samme bildene: antall riktige og tid per bilde | 5 |
| `modbus_test.py`, `modbus_trekant.py` | Tester Modbus-kommunikasjonen mot OpenPLC uten kamera | 7 |
| `demo.py`, `main.py` | Hele kjeden: bilde → OpenCV → formkode til PLC → svar fra PLC | 7 |
| `lag_gratone.py`, `lag_utsnitt.py`, `lag_fokusutsnitt.py` | Hjelpeskript for figurene i rapporten | – |

`resultat_benchmark_pi*.txt` er utskriften fra `benchmark_pi.py` på Pi 4, med og uten utsnitt (forsøk 5).

Eksempler:

```bash
python3 shape_detection.py --demo                 # test uten kamera
python3 shape_detection.py --image bilde.jpg
python3 ta_bilde_usb.py -f 13                     # ett bilde med fast fokus 13
python3 benchmark_pi.py ../datasett/split_scenario/test/images   # etter utpakking --onnx ../modell/best.onnx
```

## PC (`pc/`)

Trent på Windows med RTX 3060, PyTorch 2.11 (CUDA 12.8) og Ultralytics 8.4. Skriptene forventer å kjøre i samme mappe som datasettet (`split_scenario/`).

| Skript | Hva det gjør | Forsøk |
|---|---|---|
| `lag_split.py` | Lager `split_scenario/` fra Roboflow-eksporten. Scenarioene `kamera_venstre` og `skygge` blir testsett, så modellen testes på forhold den ikke har sett | 4 |
| `train_yolo.py` | Trener YOLO11n i 50 epoker, bildestørrelse 512 (ca. 2,3 min på RTX 3060) | 3, 4 |
| `teste_yolo.py` | Tester modellen på testsettet og lagrer bilder med deteksjoner | 4 |
| `export_onnx.py` | Eksporterer modellen til ONNX (opset 12) så den kan kjøres med OpenCV på Pi-en | 5 |
| `tidlige_tester/` | De første testene fra forsøk 3, før splitt etter scenario. Har faste filstier som må endres | 3 |

## Modell (`modell/`)

- `best.pt`: YOLO11n trent med splitt etter scenario (forsøk 4). 60 av 60 testbilder riktige.
- `best.onnx`: samme modell eksportert til ONNX for Pi-en.
- `treningsinnstillinger.yaml` og `treningsresultater.csv`: innstillinger og tap/mål per epoke.

Klassene er `Firkant`, `Sirkel` og `Trekant`, i den rekkefølgen.

## Datasett (`datasett/`)

`split_scenario.zip` må pakkes ut før bruk. Den inneholder ca. 210 egne bilder av tre figurer på beltet i sju scenarioer (normal, kamera_hoyre, kamera_venstre, kamera_rotasjon, redusert_lys, skygge og svart_sirkel). Bildene er tatt med USB-kameraet i et midlertidig oppsett, merket i Roboflow og skalert til 512×512. Treningssettet inneholder også augmenterte kopier fra Roboflow. Etiketter er i YOLO-format.

`metadata_originalbilder.csv` viser figur og scenario for hvert originalbilde.

## PLC (`plc/`)

`modbus_plc.st` er testprogrammet fra forsøk 7. Det leser formkoden i `%MW0` (Modbus-register 1024) og svarer i `%MW1` (register 1025): 11 for sirkel, 21 for trekant, 31 for firkant og 0 ellers. `plc.xml` er prosjektfilen for OpenPLC Editor. Programmet styrer ikke fabrikken ennå.

Formkoder: 0 = ingen form, 1 = sirkel, 2 = trekant, 3 = firkant.

## Begrensninger

Alle bilder er tatt i et midlertidig oppsett, med kameraet teipet til en PC over bore- og fresestasjonen. Resultatene må derfor testes på nytt når et fast kamerafeste er på plass. Tiden på Raspberry Pi 3 er ikke målt. Se kapittel 5 og 7 i rapporten.
