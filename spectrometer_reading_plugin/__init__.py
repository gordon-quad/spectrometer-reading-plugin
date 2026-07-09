# -*- coding: utf-8 -*-
from __future__ import annotations

from contextlib import suppress

import board
import pioreactor.actions.led_intensity as led_utils
from pioreactor import types as pt
from pioreactor.background_jobs.base import BackgroundJobWithDodgingContrib
from pioreactor.background_jobs.leader.mqtt_to_db_streaming import produce_metadata
from pioreactor.background_jobs.leader.mqtt_to_db_streaming import register_source_to_sink
from pioreactor.background_jobs.leader.mqtt_to_db_streaming import TopicToParserToTable
from pioreactor.cli.run import run
from pioreactor.config import config
from pioreactor.exc import HardwareNotFoundError
from pioreactor.utils.timing import current_utc_datetime
from pioreactor.utils.timing import RepeatedTimer
from pioreactor.whoami import get_assigned_experiment_name
from pioreactor.whoami import get_unit_name

from spectrometer_reading_plugin._vendor import adafruit_as7343


def parser(topic: str, payload: pt.MQTTMessagePayload) -> dict:
    metadata = produce_metadata(topic)

    return {
        "experiment": metadata.experiment,
        "pioreactor_unit": metadata.pioreactor_unit,
        "timestamp": current_utc_datetime(),
        "reading": float(payload),
        "band": int(metadata.rest_of_topic[-1].removeprefix("band_")),
    }


register_source_to_sink(
    [
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_405",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_425",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_450",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_475",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_515",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_555",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_550",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_600",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_640",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_690",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_745",
            parser,
            "as7343_spectrum_readings",
        ),
        TopicToParserToTable(
            "pioreactor/+/+/spectrometer_reading/band_855",
            parser,
            "as7343_spectrum_readings",
        ),
    ]
)


class SpectrometerReading(BackgroundJobWithDodgingContrib):

    job_name = "spectrometer_reading"

    published_settings = {
        "band_405": {"datatype": "float", "unit": "AU", "settable": False},
        "band_425": {"datatype": "float", "unit": "AU", "settable": False},
        "band_450": {"datatype": "float", "unit": "AU", "settable": False},
        "band_475": {"datatype": "float", "unit": "AU", "settable": False},
        "band_515": {"datatype": "float", "unit": "AU", "settable": False},
        "band_555": {"datatype": "float", "unit": "AU", "settable": False},
        "band_550": {"datatype": "float", "unit": "AU", "settable": False},
        "band_600": {"datatype": "float", "unit": "AU", "settable": False},
        "band_640": {"datatype": "float", "unit": "AU", "settable": False},
        "band_690": {"datatype": "float", "unit": "AU", "settable": False},
        "band_745": {"datatype": "float", "unit": "AU", "settable": False},
        "band_855": {"datatype": "float", "unit": "AU", "settable": False},
    }

    def __init__(self, unit: str, experiment: str, enable_dodging_od: bool = False) -> None:
        super().__init__(
            unit=unit, experiment=experiment, enable_dodging_od=enable_dodging_od, plugin_name="spectrometer_reading_plugin"
        )

        try:
            i2c = board.I2C()
            self.sensor = adafruit_as7343.AS7343(i2c)
        except Exception:
            self.logger.error("Is the AS7343 board attached to the Pioreactor HAT?")
            self.clean_up()
            raise HardwareNotFoundError("Is the AS7343 board attached to the Pioreactor HAT?")

        self.sensor.led_current_ma = config.getfloat("spectrometer_reading.config", "led_current_mA")
        # there is currently a lower-bound to the current. Ex: if a user provided 0, the current is actually 4. https://github.com/adafruit/Adafruit_CircuitPython_AS7343/blob/main/adafruit_as7343.py#L675-663

        self.sensor.gain = 10  # use max gain - vary the LED current to avoid saturation
        self.is_setup_done = False
        self._background_noise = [0.0] * 12
        self.continuous_sampling_timer: RepeatedTimer | None = None

    def record_all_bands(self) -> list[float]:
        raw_channels = list(self.sensor.all_channels)
        normalized_channels = self.normalize_by_gain_time(raw_channels)

        self.band_405 = self.normalize_by_offset(normalized_channels, 0)
        self.band_425 = self.normalize_by_offset(normalized_channels, 1)
        self.band_450 = self.normalize_by_offset(normalized_channels, 2)
        self.band_475 = self.normalize_by_offset(normalized_channels, 3)
        self.band_515 = self.normalize_by_offset(normalized_channels, 4)
        self.band_555 = self.normalize_by_offset(normalized_channels, 5)
        self.band_550 = self.normalize_by_offset(normalized_channels, 6)
        self.band_600 = self.normalize_by_offset(normalized_channels, 7)
        self.band_640 = self.normalize_by_offset(normalized_channels, 8)
        self.band_690 = self.normalize_by_offset(normalized_channels, 9)
        self.band_745 = self.normalize_by_offset(normalized_channels, 10)
        self.band_855 = self.normalize_by_offset(normalized_channels, 11)

        if max(raw_channels) == 2**16 - 1:
            # gain is too high
            self.logger.warning("A color sensor is saturated - reduce the value of [led_current_mA] in your config.")

        return normalized_channels

    def normalize_by_offset(self, band_recordings: list[float], index: int) -> float:
        return band_recordings[index] - self._background_noise[index]

    def normalize_by_gain_time(self, band_recordings: list[int]) -> list[float]:
        # we normalize by the gain and integration time
        # https://ams.com/documents/20143/36005/AS7343_AN000633_1-00.pdf/fc552673-9800-8d60-372d-fc67cf075740
        # section 2.1
        return [x / 2 ** (self.sensor.gain - 1) / self.sensor.atime for x in band_recordings]

    def on_disconnected(self) -> None:
        super().on_disconnected()
        with suppress(AttributeError):
            self.continuous_sampling_timer.cancel()
        self.turn_off_led()

    def turn_on_led(self) -> None:
        if (
            config.getboolean("spectrometer_reading.config", "use_onboard_led")
            and config.getint("spectrometer_reading.config", "led_current_mA") > 0
        ):
            self.sensor.led_enabled = True
        else:
            pass
            # see note above

    def turn_off_led(self) -> None:
        self.sensor.led_enabled = False  # turn off the LED

    def record_background_noise(self) -> None:
        self.turn_off_led()
        # initially we record all sensors with LED off, to account for dark current, ambient light, etc.
        self._background_noise = self.normalize_by_gain_time(list(self.sensor.all_channels))

        self.logger.debug(f"Setup done, {self._background_noise=}")

    @property
    def led_state_during_spec_reading(self) -> dict:
        if config.getboolean("spectrometer_reading.config", "turn_off_leds_during_reading", fallback=True):
            return {channel: 0.0 for channel in led_utils.ALL_LED_CHANNELS}
        else:
            return {}

    def action_to_do_before_od_reading(self):
        self.turn_off_led()

    def _record_once(self) -> None:
        if not self.is_setup_done:
            with led_utils.change_leds_intensities_temporarily(
                {channel: 0.0 for channel in led_utils.ALL_LED_CHANNELS},
                unit=self.unit,
                experiment=self.experiment,
                source_of_event=self.job_name,
                pubsub_client=self.pub_client,
                verbose=False,
            ):
                self.turn_off_led()
                self.record_background_noise()

            self.is_setup_done = True
        else:
            with led_utils.change_leds_intensities_temporarily(
                self.led_state_during_spec_reading,
                unit=self.unit,
                experiment=self.experiment,
                source_of_event=self.job_name,
                pubsub_client=self.pub_client,
                verbose=False,
            ):
                self.turn_on_led()
                self.record_all_bands()
                if not config.getboolean("spectrometer_reading.config", "always_keep_led_on", fallback=False):
                    self.turn_off_led()

    def action_to_do_after_od_reading(self) -> None:
        self._record_once()

    def _record_continuously(self) -> None:
        if self.state != self.READY or self.currently_dodging_od:
            return
        self._record_once()

    def initialize_dodging_operation(self) -> None:
        with suppress(AttributeError):
            self.continuous_sampling_timer.cancel()

    def initialize_continuous_operation(self) -> None:
        with suppress(AttributeError):
            self.continuous_sampling_timer.cancel()

        samples_per_second = config.getfloat("od_reading.config", "samples_per_second", fallback=0.2)
        if samples_per_second <= 0:
            self.logger.error("od_reading.config.samples_per_second must be greater than 0 for continuous sampling.")
            self.clean_up()
            return

        self.continuous_sampling_timer = RepeatedTimer(
            1.0 / samples_per_second,
            self._record_continuously,
            job_name=self.job_name,
            run_immediately=True,
            logger=self.logger,
        ).start()


@run.command(name="spectrometer_reading")
def start_spectrometer_reading() -> None:
    """
    Start spectrometer reading from the AS7343 sensor.
    """
    unit = get_unit_name()
    exp = get_assigned_experiment_name(unit)
    enable_dodging_od = config.getboolean("spectrometer_reading.config", "enable_dodging_od", fallback=False)
    job = SpectrometerReading(unit=unit, experiment=exp, enable_dodging_od=enable_dodging_od)
    job.block_until_disconnected()
