# powertrace

powertrace is a low-voltage electrical load logger for startup, steady-state and intermittent events. it calculates voltage, current, power, energy and inrush metrics, then freezes evidence around current transients so one short fault does not disappear into an average.

the repository includes deterministic normal, startup, stall and intermittent profiles. the analysis and dashboard run without a sensor board.

## features

- calculates mean and rms voltage and current.
- calculates peak current, crest factor, average power and integrated energy.
- compares peak current with the final steady-state window to report inrush ratio.
- captures configurable pre-trigger and post-trigger samples around overcurrent events.
- distinguishes a high peak from sustained rms overcurrent.
- simulates startup sag, motor stall and separated intermittent spikes.
- serves a local voltage/current dashboard.
- includes esp32 serial-stream firmware with explicit calibration constants.

## quick start

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
powertrace simulate --profile startup
powertrace serve
```

open `http://127.0.0.1:8045` and select a load profile.

## hardware boundary

the included sketch reads two conditioned analog inputs and emits newline-delimited JSON over USB serial. the placeholder counts-to-units constants must be replaced with calibration from the complete voltage divider, current sensor, ADC reference and offset circuit.

development should use an isolated low-voltage dc supply and a load whose maximum current is inside the sensor, wiring and protection ratings.

## running tests

```sh
python -m unittest discover -s tests -v
```

the tests verify constant-load energy integration, startup inrush, sustained stall alarm capture and separation of intermittent events.

## important limitation

powertrace is not a CAT-rated meter, protective relay or mains measurement instrument. an esp32 development board and hobby sensor circuit do not provide the isolation, creepage, transient rating or enclosure required for line-voltage work. keep the prototype on a protected low-voltage bench system.

