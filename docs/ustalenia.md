# Ustalenia z uruchamiania sprzętu (2026-11-28)

Wersja angielska: [findings.md](findings.md).

> [!NOTE]
> **Aktualizacja (później 2026-11-28): rozwiązane.** Adapter przelutowany (A → 3V3, D → G,
> B → 220 Ω → B6, C → 220 Ω → B7, 4,7 kΩ do 3V3). Bez Navigatora: A = 3,3 V, B/C = 3,3 V,
> D = 0 V, `pull-ups at boot: SCL yes, SDA yes`. Z Navigatorem: `scan: 0x28`,
> `Navigator bridge at 0x28: OK`. Czyli B = SCL, C = SDA. Dalsze sekcje to historia.

**W skrócie:** pinout TRRS Navigatora ustaliliśmy testem diod. Okazało się, że adapter jest
teraz **polutowany źle**. Zanim podłączysz Navigatora, trzeba go przelutować.

## 1. Jaki pinout ma Navigator

### Jak mierzyliśmy

- Kabel TRRS był wpięty **tylko w Navigatora**. Drugi koniec, czyli wolny wtyk, mierzyliśmy
  bezpośrednio sondami miernika.
- Nic nie było zasilane, adapter był odłączony.
- Miernik: Habotest HT116 w trybie diody. Żeby go włączyć, naciskasz AUTO/FUNC, aż zaświeci
  się symbol ▶|. Czarny przewód idzie do gniazda COM.

Części metalowe wtyku, licząc od czubka:

```
 [A] czubek | [B] 1. pierścień | [C] 2. pierścień | [D] tuleja (najdłuższa, przy plastiku)
```

![Wtyk TRRS: A czubek = VCC 3,3 V, B 1. pierścień = SCL, C 2. pierścień = SDA, D tuleja = GND](trrs_plug.svg)

### Wyniki

| Czerwona sonda | Czarna sonda | Odczyt |
|---|---|---|
| D | A | 0,47 V |
| D | B | 0,59 V |
| D | C | 0,59 V |
| A | D | 1,3 V |
| B | D | 1,9 V |
| C | D | 1,9 V |

### Wnioski

| Część wtyku | Sygnał | Dlaczego |
|---|---|---|
| **D** (tuleja) | **GND (masa)** | Przewodzi do wszystkich pozostałych styków. Tak działają diody zabezpieczające w układach, które łączą każdy pin z masą. |
| **A** (czubek) | **VCC 3,3 V** | Ma najmniejszy spadek w drugą stronę (1,3 V), bo to bezpośrednia ścieżka zasilania układów. |
| **B** (1. pierścień) | **I2C** (SDA albo SCL) | B i C dają identyczne odczyty, więc to para linii sygnałowych. 1,9 V ≈ ścieżka zasilania (1,3 V) plus jedna dioda (ok. 0,6 V). |
| **C** (2. pierścień) | **I2C** (SDA albo SCL) | jak wyżej |

Nie wiadomo jeszcze, który z B/C to SDA, a który SCL. To nie jest problem: obie linie są
typu open-drain, więc zamiana B6 ↔ B7 niczego nie uszkodzi. Jeśli skan nic nie znajdzie,
po prostu je zamień.

## 2. Obecny stan adaptera (ŹLE)

| Pad Adafruit 5764 | Teraz podłączony do | Problem |
|---|---|---|
| Sleeve | G | OK |
| Ring | 3V3 (bezpośrednio) | Ring to najpewniej **C, czyli linia I2C**. 3,3 V zasilałoby Navigatora „od tyłu” przez diodę zabezpieczającą. |
| Left | 220 Ω → B7 | Left to najpewniej **A, czyli VCC** |
| Right | 220 Ω → B6 | OK (I2C) |

> [!CAUTION]
> **Nie podłączaj Navigatora w tym stanie.**

### Pozostałe obserwacje

- Z rezystorami 4,7 kΩ do 3V3 pady Left/Right miały 3,3 V. Bez nich mają ok. 1,1 V: linie
  „wiszą”, bo są open-drain bez rezystorów podciągających. Tak ma być.
- Firmware `i2c_scan` pokazywał `pull-ups at boot: SCL NO, SDA NO`, chociaż na padach było
  3,3 V. Oznacza to przerwę między padami lub węzłem rezystorów a pinami B6/B7, najpewniej na
  płytce stykowej (słaby styk dupontów albo nóżek rezystorów). Sprawdź to, mierząc napięcie
  bezpośrednio na pinach B6/B7 BlackPilla.
- Wszystkie wcześniejsze wyniki `scan: nothing` były zrobione z kablem wpiętym tylko w moduł
  Adafruit, bez Navigatora na drugim końcu. Nic więc nie mówią o samym Navigatorze.
- Rezystory 4,7 kΩ są teraz odłączone.
- Zamiast rezystorów szeregowych 150 Ω są 220 Ω. To w porządku: przy 4,7 kΩ podnosi to
  poziom niski o ok. 0,15 V.

## 3. Co dalej

1. **Sprawdź ciągłością, który pad modułu to które A/B/C/D.** Spodziewamy się A = Left,
   B = Right, C = Ring, D = Sleeve, ale to jeszcze nie jest potwierdzone. Jeden koniec kabla
   wepnij w moduł. Na drugim wtyku dotykaj sondą kolejno A/B/C/D, a drugą sondą szukaj, przy
   którym padzie miernik piszczy.
2. **Przelutuj (USB odłączone):**

   | Pad (część wtyku) | BlackPill |
   |---|---|
   | A (VCC) | **3V3**, bezpośrednio, bez rezystora |
   | D (GND) | **G** |
   | B (I2C) | 220 Ω → **B6** |
   | C (I2C) | 220 Ω → **B7** |

3. **Sprawdź bez Navigatora:** podłącz USB. Pad A ma mieć ok. 3,3 V, a pad D 0 V.
4. **Podłącz Navigatora** przy odłączonym USB. Potem podłącz USB i uruchom `qmk console`
   (`i2c_scan` jest już wgrany). Oczekiwany wynik: `scan: 0x28` i zapalona dioda C13.
   - `pull-ups at boot: NO, NO`: dolutuj 4,7 kΩ z B6 do 3V3 i z B7 do 3V3.
   - pull-upy `yes`, ale `scan: nothing`: zamień B6 ↔ B7.
5. Gdy zadziała, przepisz potwierdzony pinout do `docs/WIRING.md`, `docs/wiring.svg`,
   `docs/TODO.md` i `AGENTS.md`.
