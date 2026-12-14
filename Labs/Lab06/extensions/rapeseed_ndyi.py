"""Rapeseed (oilseed rape) flowering detector: NDYI with an NDVI vegetation gate.

Scientific basis
----------------
Flowering oilseed rape is covered by bright yellow petals. Yellow reflects green
light strongly and absorbs blue, so the Normalized Difference Yellowness Index

    NDYI = (green - blue) / (green + blue)          Sentinel-2: B03, B02

rises sharply during flowering.
  * Sulik, J.J. & Long, D.S. (2016). Spectral considerations for modeling yield of
    canola. Remote Sensing of Environment, 184, 161-174.  (introduces NDYI)
  * d'Andrimont, R., Taymans, M., Lemoine, G., Ceglar, A., Yordanov, M. &
    van der Velde, M. (2020). Detecting flowering phenology in oil seed rape
    parcels with Sentinel-1 and -2 time series. Remote Sensing of Environment,
    239, 111660.  (applies NDYI to Sentinel-2 rapeseed flowering)

Bare soil is also slightly "yellow" in this ratio, so a pixel is a flowering
candidate only if it is also clearly vegetated:

    NDVI = (nir - red) / (nir + red)                 Sentinel-2: B08, B04

    flowering = 1  if NDYI > ndyi_threshold and NDVI >= ndvi_minimum
                0  if observed but not flowering
                NaN if unknown (outside AOI, cloud/SCL-excluded, no data, zero denominator)

The thresholds are provisional starting values, to be calibrated against fields
confirmed as flowering in true-colour imagery (see submission/science_plan.md).
Inputs are calibrated reflectance supplied by the shared preparation: no
division by 10 000 and no offset here.
"""
import numpy as np
from eo_processing.products import ProductResult, normalized_difference


class RapeseedNDYI:
    name = "rapeseed_ndyi"
    version = "1.0.0"
    required_bands = ("blue", "green", "red", "nir")
    output_roles = ("ndyi", "ndvi", "flowering")
    primary_role = "ndyi"
    nominal_range = (-1.0, 1.0)
    default_parameters = {"epsilon": 0.000001, "ndyi_threshold": 0.4, "ndvi_minimum": 0.3}

    def calculate(self, bands, valid, parameters, pixel_area_m2):
        eps = parameters["epsilon"]
        # normalized_difference returns NEW float arrays; the input bands are not modified.
        ndyi = normalized_difference(bands["green"], bands["blue"], eps)
        ndvi = normalized_difference(bands["nir"], bands["red"], eps)

        # A pixel is observed only if it is valid AND both indices are defined.
        # Both index layers record the same unknown pixels, so the outputs stay consistent.
        observed = np.asarray(valid, dtype=bool) & np.isfinite(ndyi) & np.isfinite(ndvi)
        ndyi[~observed] = np.nan
        ndvi[~observed] = np.nan

        flowering = np.full(ndyi.shape, np.nan, dtype="float32")
        is_flowering = (ndyi > parameters["ndyi_threshold"]) & (ndvi >= parameters["ndvi_minimum"])
        flowering[observed] = is_flowering[observed].astype("float32")

        observed_pixels = int(np.count_nonzero(observed))
        flowering_pixels = int(np.count_nonzero(flowering == 1))

        def statistic(function, layer):
            # Explicit handling of an empty selection: no statistic exists.
            return float(function(layer[observed])) if observed_pixels else None

        metrics = {
            "observed_pixels": observed_pixels,
            "observed_area_m2": float(observed_pixels * pixel_area_m2),
            "candidate_flowering_pixels": flowering_pixels,
            "candidate_flowering_area_m2": float(flowering_pixels * pixel_area_m2),
            "candidate_flowering_fraction_of_observed":
                float(flowering_pixels / observed_pixels) if observed_pixels else None,
            "mean_ndyi": statistic(np.mean, ndyi),
            "median_ndyi": statistic(np.median, ndyi),
            "p90_ndyi": statistic(lambda x: np.percentile(x, 90), ndyi),
            "mean_ndvi": statistic(np.mean, ndvi),
            "ndyi_threshold": float(parameters["ndyi_threshold"]),
            "ndvi_minimum": float(parameters["ndvi_minimum"]),
        }
        return ProductResult({"ndyi": ndyi, "ndvi": ndvi, "flowering": flowering}, metrics)


PRODUCT = RapeseedNDYI()
