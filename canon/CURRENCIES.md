# Pacific Command — National Currency Register (1942)

**Status:** Owner-approved national currency names and Currency Unit (CU) convention, 22 December 2026. This document establishes names and the accounting/display design only; it does not implement or alter exchange rates, economic balances, borders, populations or simulation logic.

## National currencies

| Realm ID | Nation | Currency |
| --- | --- | --- |
| 01A | Suravena | Aureo |
| 01B | Naviraya | Shahi |
| 01C | Mazheran | Marka |
| 02A | Vardburg (Ilaron redesign) | Mark |
| 02B | Dunseol | Nyang |
| 02C | Oravento | Cruzado |
| 03A | Seyakara | Koban |
| 03B | Doramet | Tangka |
| 03C | Merekhet | Deban |
| 04A | Farvik | Skelling |
| 04B | Zhaoren | Quan |
| 04C | Ner | Drachma |
| 05A | Orunaka | Kane |
| 05B | Tamaruq | Anuk |
| 05C | Koralen | Korin |
| 06A | Varmeya | Varam |
| 06C | Nurakai | Kupang |
| 07A | Navarisse | Livren |
| 07B | Indravai | Fanam |
| 07C | Walim | Sikkar |
| 08A | Talumara | Daalder |
| 08B | Aruhanga | Kau |
| 08C | Chavaran | Kalan |
| 09A | Isandlmarke | Imali |
| 09B | Veyland | Skeld |
| 09C | Omarvik | Skal |
| 10A | Taluyr | Tangar |
| 10B | Samarvan | Daram |
| 10C | Yaxara | Kaan |
| 11A | Savarene | Duro |
| 11B | Daranow | Shilin |
| 11C | Maravia | Peran |
| 12A | Aravela | Sovereign |
| 12B | Rakhthai | Tical |
| 12C | Tharawa | Haitan |
| 13A | Vairao | Tiva |
| 13B | Walaroa | Salu |
| 13C | Nalaru | Marela |

Realm IDs are stable across national renames. Realm 02A is still Vardburg in the current repository; Ilaron is the selected name for its upcoming cultural redesign. Its approved currency remains the Mark unless the owner revises it. Realm 11B uses Daranow, the current name in the ruler and world-history canon (older registers may say Daromir).

## International Currency Unit (CU)

- CU is a common international unit of account, not a circulating world currency or a currency issued by any individual nation.
- Each nation issues its own named currency. All 38 national currencies begin the 1942 scenario at parity: **1 national currency unit = 1.00 CU**.
- Exchange rates subsequently float independently; the opening parity is a normalization convention, not a permanent peg or gold standard.
- Quote exchange rates as **CU per one unit of national currency**. A rate above 1.00 means appreciation against the initial reference; below 1.00 means depreciation against that reference.
- Convert national currency to CU by multiplying its amount by its current rate. Convert CU to a national currency by dividing by that currency's current rate. For direct cross-currency conversion, multiply the source amount by the source rate and divide by the destination rate.
- Every monetary figure should be displayable in CU or a national currency at the applicable exchange rate. The player may use a global display selector; changing display denomination must not alter underlying simulation values, balances, contracts, or debt obligations.
- CU is the default for international comparisons (GDP, trade, prices, reserves and procurement); domestic accounts can be viewed in their own national currency or CU.
- A transaction or obligation retains its actual currency denomination. Currency movements, monetary policy, inflation and foreign-exchange risk remain meaningful despite the common accounting reference.

Example using illustrative post-opening exchange rates (not fixed 1942 canon): 1 Cruzado = 1.25 CU; 1 Livren = 0.81 CU. A 1,000,000-Cruzado purchase is worth 1,250,000 CU, or approximately 1,543,210 Livren at those rates.

## Scope

The currency names above supersede earlier draft alternatives, including Auro (corrected to **Aureo**). Currency symbols, minor units, central-bank names, historical denominations and reserve-currency rankings have not yet been approved.
