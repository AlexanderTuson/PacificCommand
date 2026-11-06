# Name banks: status and review list

All 39 personas (13 powers x 3) now have officer and ship name data. Nothing is
connected to the game yet.

## Where things are

- `persona_data/` holds one module per power (`calayan.py`, `banyumas.py`,
  `abra.py`, `malay.py`, `tayabas.py`, `marudu.py`, `kelabit.py`, `benguet.py`,
  `kelantan.py`, `ponorogo.py`, `kenyah.py`, `apayao.py`, `besuki.py`). Each has
  CULTURES (real material from one people) and PERSONAS (recipes over three
  cultures).
- `persona_names.py` is the generator and the audit. Try:

      python persona_names.py malay_a
      python persona_names.py            (every persona)

  It prints 24 sample officers, the ship lists, an audit result, and a
  400-officer stress test.
- Current state: 39 personas, 90 cultures, every persona audits clean and fills
  a 400-officer navy with an even mix of fused, short, single-culture and
  dual-culture names.

## Destroyer themes

| Persona | Theme | Persona | Theme | Persona | Theme |
|---|---|---|---|---|---|
| calayan_a | winds | calayan_b | moons | calayan_c | trees |
| banyumas_a | coins | banyumas_b | winds | banyumas_c | birds |
| abra_a | gems | abra_b | flowers | abra_c | blades |
| malay_a | spices | malay_b | stars | malay_c | waves |
| tayabas_a | instruments | tayabas_b | trees | tayabas_c | beasts |
| marudu_a | beasts | marudu_b | drums | marudu_c | virtues |
| kelabit_a | trees | kelabit_b | moons | kelabit_c | beasts |
| benguet_a | stars | benguet_b | virtues | benguet_c | arrows |
| kelantan_a | beasts | kelantan_b | fish | kelantan_c | trees |
| ponorogo_a | trees | ponorogo_b | stars | ponorogo_c | virtues |
| kenyah_a | fish | kenyah_b | beasts | kenyah_c | drums |
| apayao_a | beasts | apayao_b | spices | apayao_c | fish |
| besuki_a | birds | besuki_b | winds | besuki_c | coins |

Thin destroyer lists (the generator falls back to numerals, "II", "III", sooner):
calayan_b moons (9), kenyah_c drums (10), benguet_c arrows (11), kelabit_b moons
(13), benguet_a stars (13).

## Names to check (written from memory, not verified)

Weakest banks first.

- **Manchu surnames** (benguet): padded to reach the minimum, some may not be
  real, and several are variant spellings of the same clan. Manchu female names
  are partly Chinese-style.
- **Formosan** (apayao): given names and "surnames" are best recollection; only
  10 light-cruiser names; fish theme has two words.
- **Tuareg** (kelabit): several light-cruiser entries are doubtful as heroes of
  one people; harbours are Niger river ports; some Ag~ patronymics are padding.
- **Maldivian** (kelantan): surnames are mostly given names reused; fish theme
  has four words; several light-cruiser people uncertain.
- **Tibetan** (calayan): few real family names; light list of noble house and
  lineage names; harbours are border trade towns; moons theme has one word.
- **Uyghur, Mongolian, Nepali, Hungarian, Punjabi** (landlocked): harbours are
  lakes, river ports, border towns or diaspora landfalls.
- **Mongolian and Uyghur surnames**: tribal, clan, title and place-style names
  because those peoples mostly lack family names.
- **Ainu** (banyumas): Ainu officer names are largely Japanese in practice.
- **Torres Strait surnames and winds** (besuki): several uncertain.
- **Tahitian birds, Chamorro coins** (besuki): one or two reliable words each.
- **Malagasy surnames** (benguet): composed in the Ra- style, not checked
  individually.
- **Sinhala star words, Moroccan wave words** (malay): unverified.
- **Fused names** everywhere are hand-built hybrids by design. They are the
  most subjective part. Read a sample and veto anything that reads badly.

## Changes already made after the writers reported

- Chamorro descriptive entries replaced (Latte Stones, Mariana Trench,
  Taga House, Islas Marianas).
- Hawaiian Mauna Kea and Kilauea removed from the battleship list (sacred in
  the living tradition).
- Yemeni "Yeha" removed (it is in Ethiopia).
- A few clumsy fused given names in the Kelantan personas removed.
- Hand-written fused given names over ten letters are now filtered out, and
  Banyumas C's list was shortened.

## Still to do

1. Your spot-check of the lists above, persona by persona.
2. Connect to the game: the game picks names by nation index through
   `nations.pick_name` and `officer_names.tradition_for`; a persona would sit
   behind those entry points, and `tests/test_shipnames.py` will need updating.
3. Reuse of the Dutch ship bank by both Banyumas and Besuki: their battleship
   and cruiser lines draw on the same Dutch names. Fine, or give Besuki a
   distinct Dutch subset.
