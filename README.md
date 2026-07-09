## Spectrometer reading plugin

Records spectrometer readings from the Adafruit AS7343 spectrometer sensor attached to your Pioreactor.

Available wavelengths:

- ![#7fff48](https://placehold.co/15/7fff48/FFF?text=\n) `405nm`
- ![#535953](https://placehold.co/15/535953/FFF?text=\n) `425nm`
- ![#0046b9](https://placehold.co/15/0046b9/FFF?text=\n) `450nm`
- ![000bf40](https://placehold.co/15/00bf40/FFF?text=\n) `475nm`
- ![#1ec21f](https://placehold.co/15/1ec21f/FFF?text=\n) `515nm`
- ![#b298b4](https://placehold.co/15/b298b4/FFF?text=\n) `555nm`
- ![#a1baa3](https://placehold.co/15/a1baa3/FFF?text=\n) `550nm`
- ![#fdc041](https://placehold.co/15/fdc041/FFF?text=\n) `600nm`
- ![#fd22df](https://placehold.co/15/fd22df/FFF?text=\n) `640nm`
- ![#fd02ff](https://placehold.co/15/fd02ff/FFF?text=\n) `690nm`
- ![#a8acaa](https://placehold.co/15/a8acaa/FFF?text=\n) `745nm`
- ![#000000](https://placehold.co/15/000000/FFF?text=\n) `855nm`


This plugin also installs a SQL table, `as7343_spectrum_readings`, that will store the readings.


### Charts

After installation, you can add specific bands as charts. Add `spec_405=1`, or whatever band(s) you want, to the `[ui.overview.charts]` section, ex:

![ui of configuration](https://user-images.githubusercontent.com/884032/282266761-c1f962f7-2ddf-45e3-9bf6-ad78b4c6b75a.png)




### Hardware installation

See [notes here](https://github.com/Pioreactor/spectrometer-reading-plugin/wiki#installation).

### How it works

1. In between optical density recordings, the white-light LED on the AS7343 board turns on, and all other LEDs from the Pioreactor's LED channels turn off.
2. The light is reflected back towards the board, with some wavelengths being absorbed by the culture.
3. All sensors for each wavelength are recorded to MQTT and the SQLite3 database (see below)
4. The onboard LED is turned off.

If `od_reading` is not running, this job samples continuously at the same rate as `[od_reading.config].samples_per_second`. When `od_reading` starts, the job switches to dodging mode automatically.

Each wavelength is sent to MQTT under the topics:

```
pioreactor/<unit>/<experiment>/spectrometer_reading/band_<xxx>
```

And it is also placed in the SQL table `as7343_spectrum_readings`.


#### Using a different LED

You can provide a 5mm LED instead of using the onboard one. We suggest using the following config to accomplish this:

```
led_current_mA=0
turn_off_leds_during_reading=0
```

### Hardware requirements

 - Requires the [Adafruit board AS7343](https://www.adafruit.com/product/4698) and a StemmaQT 4pin cable.

### Vendored dependency

This plugin vendors Adafruit's `adafruit_as7343.py` module in `spectrometer_reading_plugin/_vendor/`.
License and provenance are included in:

- `spectrometer_reading_plugin/_vendor/LICENSE_adafruit_as7343.txt`
- `spectrometer_reading_plugin/_vendor/NOTICE_adafruit_as7343.txt`
