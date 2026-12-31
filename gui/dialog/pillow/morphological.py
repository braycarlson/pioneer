from __future__ import annotations

from gui.dialog.pillow.blur import PILKernelDialog


class PILBlackHat(PILKernelDialog):
    filter_name = 'black_hat'
    signal_name = 'pil_black_hat'
    title = 'Black Hat'


class PILClosing(PILKernelDialog):
    filter_name = 'closing'
    signal_name = 'pil_closing'
    title = 'Closing'


class PILDilation(PILKernelDialog):
    filter_name = 'dilation'
    signal_name = 'pil_dilation'
    title = 'Dilation'


class PILErosion(PILKernelDialog):
    filter_name = 'erosion'
    signal_name = 'pil_erosion'
    title = 'Erosion'


class PILMorphologicalGradient(PILKernelDialog):
    filter_name = 'morphological_gradient'
    signal_name = 'pil_morphological_gradient'
    title = 'Morphological Gradient'


class PILOpening(PILKernelDialog):
    filter_name = 'opening'
    signal_name = 'pil_opening'
    title = 'Opening'


class PILTopHat(PILKernelDialog):
    filter_name = 'top_hat'
    signal_name = 'pil_top_hat'
    title = 'Top Hat'
