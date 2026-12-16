"""
+======================================================================+
|                    P I P E S C H R O D - T D                         |
|   Time-Dependent companion to PipeSchrod: 2D wavepacket scattering   |
|   and harmonic quantum revivals - the engines behind QRodinger art   |
|   Author  : Dr. Yasser Mustafa                                       |
+======================================================================+

    from pipeschrod_td.scattering import scattering_field
    from pipeschrod_td.revival import HarmonicRevival
"""

from .scattering import propagate_wavepacket, luminance_potential, scattering_field
from .revival import HarmonicRevival, hermite_basis, overlap

__version__ = "0.1.0"
__author__ = "Dr. Yasser Mustafa"

__all__ = ["propagate_wavepacket", "luminance_potential", "scattering_field",
           "HarmonicRevival", "hermite_basis", "overlap"]
