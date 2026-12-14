"""Independent checks for extensions/rapeseed_ndyi.py.

Expected values are calculated BY HAND from the published equations, not by
calling the same code:
    NDYI = (green - blue) / (green + blue)      NDVI = (nir - red) / (nir + red)
Reflectances are representative values for each surface type, chosen so the
arithmetic is easy to verify on paper. Run:  python -m pytest tests/test_rapeseed_ndyi.py -v
"""
import json
from pathlib import Path
import numpy as np
import pytest
from eo_processing.products import load_product

PLUGIN = Path(__file__).resolve().parents[1] / "extensions" / "rapeseed_ndyi.py"

# Columns:            blue  green red   nir     hand NDYI        hand NDVI        flowering?
PIXELS = {
    "flowering_rape": (0.04, 0.12, 0.10, 0.40),  # 0.08/0.16 = 0.500 0.30/0.50 = 0.600  yes
    "green_crop":     (0.03, 0.06, 0.03, 0.45),  # 0.03/0.09 = 0.333 0.42/0.48 = 0.875  no (NDYI too low)
    "bare_soil":      (0.08, 0.10, 0.12, 0.20),  # 0.02/0.18 = 0.111 0.08/0.32 = 0.250  no
    "yellow_no_veg":  (0.05, 0.15, 0.14, 0.18),  # 0.10/0.20 = 0.500 0.04/0.32 = 0.125  no (NDVI gate)
}
HAND = {"flowering_rape": (0.500, 0.600, 1.0), "green_crop": (1/3, 0.875, 0.0),
        "bare_soil": (1/9, 0.250, 0.0), "yellow_no_veg": (0.500, 0.125, 0.0)}


def make_bands():
    names = list(PIXELS) + ["cloud_masked", "zero_denominator"]
    values = list(PIXELS.values()) + [(0.30, 0.32, 0.31, 0.35), (0.0, 0.0, 0.10, 0.40)]
    array = np.array(values, dtype="float64").T.reshape(4, 1, len(names))
    bands = {role: array[i].copy() for i, role in enumerate(("blue", "green", "red", "nir"))}
    valid = np.ones((1, len(names)), dtype=bool)
    valid[0, names.index("cloud_masked")] = False   # e.g. SCL cloud: must become unknown
    return names, bands, valid


@pytest.fixture(scope="module")
def product():
    product, declaration = load_product("rapeseed_ndyi", PLUGIN)   # the package's own loader
    assert declaration["required_bands"] == ["blue", "green", "red", "nir"]
    return product


def run(product, **overrides):
    names, bands, valid = make_bands()
    originals = {k: v.copy() for k, v in bands.items()}
    params = {**product.default_parameters, **overrides}
    result = product.calculate(bands, valid, params, pixel_area_m2=100.0)
    for role in bands:                                   # inputs must not be modified
        np.testing.assert_array_equal(bands[role], originals[role])
    return names, result


def test_hand_calculated_pixels(product):
    names, result = run(product)
    for i, name in enumerate(names[:4]):
        ndyi, ndvi, flowering = HAND[name]
        assert result.layers["ndyi"][0, i] == pytest.approx(ndyi, abs=1e-6), name
        assert result.layers["ndvi"][0, i] == pytest.approx(ndvi, abs=1e-6), name
        assert result.layers["flowering"][0, i] == flowering, name


def test_band_order_and_sign(product):
    # Swapping blue/green (or nir/red) would make these negative: catches a band-order mistake.
    names, result = run(product)
    assert result.layers["ndyi"][0, names.index("flowering_rape")] > 0
    assert result.layers["ndvi"][0, names.index("green_crop")] > 0


def test_invalid_pixels_are_unknown_in_every_layer(product):
    names, result = run(product)
    for name in ("cloud_masked", "zero_denominator"):
        i = names.index(name)
        for role in ("ndyi", "ndvi", "flowering"):
            assert np.isnan(result.layers[role][0, i]), (name, role)


def test_class_zero_is_a_real_class_not_nodata(product):
    names, result = run(product)
    assert result.layers["flowering"][0, names.index("bare_soil")] == 0.0   # observed, not flowering


def test_threshold_parameter_is_respected(product):
    names, result = run(product, ndyi_threshold=0.6)     # 0.5 is no longer above the threshold
    assert result.layers["flowering"][0, names.index("flowering_rape")] == 0.0


def test_metrics_are_hand_checkable_and_json(product):
    names, result = run(product)
    m = result.metrics
    json.dumps(m)                                        # must be JSON compatible
    assert m["observed_pixels"] == 4                     # 6 pixels - cloud - zero denominator
    assert m["candidate_flowering_pixels"] == 1
    assert m["candidate_flowering_area_m2"] == 100.0
    assert m["candidate_flowering_fraction_of_observed"] == pytest.approx(0.25)
    assert m["mean_ndyi"] == pytest.approx((0.5 + 1/3 + 1/9 + 0.5) / 4, abs=1e-6)


def test_no_observed_pixels_gives_explicit_none(product):
    _, bands, valid = make_bands()
    result = product.calculate(bands, np.zeros_like(valid), product.default_parameters, 100.0)
    assert result.metrics["observed_pixels"] == 0
    assert result.metrics["mean_ndyi"] is None
    assert result.metrics["candidate_flowering_fraction_of_observed"] is None
    assert np.isnan(result.layers["flowering"]).all()
