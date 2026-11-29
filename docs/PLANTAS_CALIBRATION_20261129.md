# Plantas RGB calibration

Owner observations on 2026-11-29 establish the active Plantas mapping at address
48 as RGB on channels 48, 49 and 50, without a master dimmer. The fixture's
physical menu was not read or reprogrammed.

The historical seven-channel profile emitted `[64, 0, 0, 255]` on 48–51 for
blue at 25% brightness. Rafael observed red. A bounded diagnostic then emitted
`[0, 64, 0, 0]`; Rafael confirmed Plantas green while Peces remained green.
This also confirms that Plantas' green LEDs responded during this test.

The corrected profile occupies only 48–50. Channels 51–54 remain unassigned;
the next fixture still starts at 55. RGB brightness is multiplied in software
because this fixture has no separate dimmer. White is mixed using RGB. Existing
fixtures with physical master and white channels retain their behavior.

Power controls remain in Kasa/Nexxt through Atlas lighting power capabilities.
DMX color requests do not turn outlets on or off. Neither this change nor a
successful API response proves physical light output without observation.

Examples inside Atlas Control:

- `Pon tacho Plantas en verde` / `Set the plants light to green`.
- `Pon tacho Plantas en azul` / `Set the plants light to blue`.

Automated calibration tests inspect actual ArtDmx payload bytes, including
brightness, white, boundaries and preservation of every other channel. Network
transmission is mocked in these tests.
