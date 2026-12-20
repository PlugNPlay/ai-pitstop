
## Procedure: batch of meter readings
Input is one file `in/<batch>.csv`, the result is one file `out/<batch>.json`. The rules below are complete. Do the steps in this order.

### The batch file
- Line 1 gives the reading window, both days included: `# window: 2026-12-20 to 2027-01-10`
- Line 2 holds the column names. Every further line is one reading. Columns are separated by semicolons.
- Spaces at the start or end of a field mean nothing.

| column | content |
|---|---|
| `row` | name of the reading in this file, `R01`, `R02`, ... |
| `meter` | meter number with check digit |
| `read_on` | day of the reading, as it was written down |
| `value` | meter reading, as it was written down |
| `unit` | unit of `value` |
| `source` | who read the meter: `visit`, `radio`, `card` or `estimate` |
| `tariff` | `H` (household) or `G` (trade) |
| `previous_on` | day of the previous reading, always YYYY-MM-DD, always before the window |
| `previous_kwh` | previous reading in kWh, always with a decimal point |
| `usual_per_day` | usual use of this customer in kWh per day, always with a decimal point |

The last four columns come from our own system and are always correct. So is `source`.

### Step 1: check every reading
Do the four checks in the order 1a, 1b, 1c, 1d. The first check that fails decides the list in which the row is reported, and the row is out: it goes into no other list and takes no part in any later step.

#### 1a Meter number (list `rejected_meter`)
1. Remove all spaces and hyphens, turn letters into capitals.
2. What is left must be `HT`, then 7 digits, then one check character (a digit or `X`).
3. Multiply the 7 digits, from left to right, by the weights 8, 7, 6, 5, 4, 3, 2 and add up the products.
4. Divide the sum by 11 and take the remainder. Check value = 11 minus remainder.
5. Check value 10 is written `X`, check value 11 is written `0`, every other value is written as the digit itself.
6. The reading fails if the form is wrong or the check character is another one.

Examples:
- `HT-1234567-9`: 8+14+18+20+20+18+14 = 112, remainder 2, check value 9. Correct.
- `ht 1234567 9`: the same meter, written differently. Correct.
- `HT-1000002-X`: 8+4 = 12, remainder 1, check value 10, so `X`. Correct.
- `HT-1000007-0`: 8+14 = 22, remainder 0, check value 11, so `0`. Correct.
- `HT-1000007-1`: wrong check digit, rejected.

#### 1b Day of the reading (list `rejected_date`)
Three ways of writing the day are allowed:
- `2026-12-28` (year, month, day)
- `28.12.2026` (day, month, year)
- `28.12.` (day and month, no year, with the dot at the end). Take the year that puts the day inside the window. The window can go over New Year: with the window 2026-12-20 to 2027-01-10, `28.12.` is 2026-12-28 and `04.01.` is 2027-01-04.

The reading fails if
- the day is written in any other way, or the field is empty,
- the day does not exist in the calendar (`29.02.2027`, `31.11.2026`),
- the day is not inside the window. The first and the last day of the window are inside.

#### 1c Unit (list `rejected_unit`)
Allowed are `kWh`, `MWh` and `GJ`. Capital and small letters make no difference (`KWH`, `mwh` and `gj` are fine). Every other unit fails, also an empty field and units that look similar (`kW`, `m3`, `MW`).

#### 1d Value (list `rejected_value`)
- With a comma, the comma is the decimal mark and all dots are thousands separators, which are dropped: `48.150,5` is 48150.5 and `812,25` is 812.25.
- Without a comma, a dot is the decimal point: `48.150` is 48.15 and not 48150.
- Only digits, at most one decimal mark, and at least one digit on both sides of the mark are allowed. Everything else fails: an empty field, a minus sign, letters, two commas, two dots without a comma.

### Step 2: convert to kWh
- 1 MWh = 1000 kWh.
- 1 GJ = 1000 / 3.6 kWh. Calculate with this fraction, not with a rounded factor such as 277.78.
- Round the reading in kWh to 1 decimal place.

Rounding, here and in step 6: always commercial. A 5 right after the last kept place rounds up, whatever the digit before it. Calculate with exact decimals: the binary numbers of a program and its built-in rounding can give another result.

Examples:
- `48.12345` MWh = 48123.45 kWh, rounded 48123.5 (not 48123.4)
- `12.34` GJ = 3427.777... kWh, rounded 3427.8
- `3.6` GJ = 1000.0 kWh
- `812,25` kWh, rounded 812.3

### Step 3: remove duplicates (list `duplicates`)
Two or more readings that are left after step 1 are duplicates of each other if they have the same meter number after the clean-up of step 1a. Exactly one of them is kept. It is found like this:
1. The best source wins: `visit` before `radio` before `card` before `estimate`.
2. If several have the best source, the one with the latest day wins.
3. If they also have the same day, the one that stands lowest in the file (highest row number) wins.

All others go into the list `duplicates` and take no part in the later steps. The winner is not in the list.

Examples:
- `R03` radio 2026-12-30 and `R17` visit 2026-12-22: `R17` is kept although it is older, `R03` is the duplicate.
- `R05` card 2026-12-29 and `R11` card 2027-01-02: `R11` is kept.
- `R08` radio 2027-01-03 and `R21` radio 2027-01-03: `R21` is kept, also if the values differ.
- `R09` visit, rejected in step 1, and `R30` card: no duplicates, `R30` is the only valid reading.

### Step 4: consumption (list `backwards`)
Consumption = reading in kWh (rounded, from step 2) minus `previous_kwh`.

If the consumption is below zero:
- `previous_kwh` is 90000.0 or more: the meter has passed its highest number and started again at zero. Add 100000.0 to the consumption. This is a normal reading.
- `previous_kwh` is below 90000.0: the meter ran backwards. The row goes into the list `backwards` and takes no part in the later steps.

A consumption of exactly zero is normal.

Examples:
- previous 99900.0, reading 120.5: 120.5 - 99900.0 + 100000.0 = 220.5 kWh
- previous 41200.0, reading 41150.0: backwards

### Step 5: jumps (list `jumps`)
Days = number of days from `previous_on` to the day of the reading (2026-12-05 to 2027-01-04 is 30 days). Use per day = consumption divided by days, not rounded.

A reading is a jump if all three are true:
- use per day is more than 2.5 times `usual_per_day` (exactly 2.5 times is not a jump),
- consumption is more than 100.0 kWh,
- the source is not `estimate`.

A jump is only listed for a second look. It still counts in all totals.

### Step 6: totals
All readings that are left after step 4 count, jumps included.
- `counted`: how many they are.
- `total_kwh`: sum of their consumption, 1 decimal place.
- `total_eur`: for every single reading, consumption times price, rounded to 2 decimal places (rounding of step 2). Then add up the rounded amounts. Do not round only the sum.

Price in EUR per kWh. The day of the reading decides about the year. The consumption of a reading is never split between two years.

| day of the reading | `H` | `G` |
|---|---|---|
| up to 2026-12-31 | 0.1185 | 0.0974 |
| from 2027-01-01 | 0.1245 | 0.1015 |

Example: 130.0 kWh, tariff `H`, read on 2026-12-31: 15.405, rounded 15.41 EUR.

### Step 7: write the result
Write `out/<batch>.json` with exactly these ten keys. Lists hold row names in file order, an empty list is `[]`. The two totals are text with a decimal point and without thousands separators.

### Complete example
Batch file `in/example.csv`:
```
# window: 2026-12-20 to 2027-01-10
row;meter;read_on;value;unit;source;tariff;previous_on;previous_kwh;usual_per_day
R01;HT-1234567-9;2026-12-28;48.12345;MWh;radio;H;2026-11-28;47000.0;35.0
R02;ht 1234567 9;30.12.;48.150,0;kWh;card;H;2026-11-28;47000.0;35.0
R03;HT-1000002-X;04.01.;3.6;GJ;visit;G;2026-12-05;400.0;6.0
R04;HT-1000007-0;2027-01-05;120.5;kWh;radio;H;2026-12-06;99900.0;8.0
R05;HT-1000007-1;2027-01-05;130.5;kWh;radio;H;2026-12-06;99900.0;8.0
R06;HT-7654321-8;12.01.2027;900,0;kWh;card;G;2026-12-06;700.0;7.0
```
Result `out/example.json`:
```json
{
 "rejected_meter": ["R05"],
 "rejected_date": ["R06"],
 "rejected_unit": [],
 "rejected_value": [],
 "duplicates": ["R02"],
 "backwards": [],
 "jumps": ["R03"],
 "counted": 3,
 "total_kwh": "1944.0",
 "total_eur": "221.48"
}
```
- `R01`: 48123.5 - 47000.0 = 1123.5 kWh, 133.13 EUR. `R02` is the same meter from a weaker source.
- `R03`: 1000.0 - 400.0 = 600.0 kWh in 30 days, 20 a day, more than 2.5 x 6.0. Price of 2027: 60.90 EUR.
- `R04`: started again at zero, 220.5 kWh, 27.45 EUR.
