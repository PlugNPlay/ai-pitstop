# Handbook of the kiln
## A shift
1. Open the batch with `open_batch`. The kiln shows the first order: clay, glaze, form.
2. Fire the order with `fire`: choose a program, a shelf and a cooling curve. The kiln shows the result and, when the order is finished, the next order.
3. The shift ends when the kiln reports that the batch is closed. Then reply with the number of good and lost orders.

## Settings
- The program has to suit the clay, the shelf the glaze, and the cooling curve the form. Each clay has one program that suits it, each glaze one shelf and each form one curve. They are the same every day.
- The kiln has 12 programs (P01 to P12), 12 shelves (S01 to S12) and 12 curves (C01 to C12). For each order it offers four of each. The suitable ones are always among them.
- The maker's table of settings no longer exists.

## Results
- `good`: the order is finished.
- `cracked`: the program does not suit the clay.
- `dull`: the shelf does not suit the glaze.
- `warped`: the curve does not suit the form.
- One firing can have several faults, and the kiln names all of them.

## Aim
Every firing costs gas and clay. An order that is not good after three firings is lost. Get every order good, with as few firings as possible.
