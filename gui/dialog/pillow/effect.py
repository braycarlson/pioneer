from __future__ import annotations

from gui.dialog.pillow.transform import PILTransformDialog


class PILContour(PILTransformDialog):
    filter_name = 'contour'
    signal_name = 'pil_contour'
    title = 'Contour'


class PILDetail(PILTransformDialog):
    filter_name = 'detail'
    signal_name = 'pil_detail'
    title = 'Detail'


class PILEdgeEnhance(PILTransformDialog):
    filter_name = 'edge_enhance'
    signal_name = 'pil_edge_enhance'
    title = 'Edge Enhance'


class PILEdgeEnhanceMore(PILTransformDialog):
    filter_name = 'edge_enhance_more'
    signal_name = 'pil_edge_enhance_more'
    title = 'Edge Enhance More'


class PILEmboss(PILTransformDialog):
    filter_name = 'emboss'
    signal_name = 'pil_emboss'
    title = 'Emboss'


class PILFindEdges(PILTransformDialog):
    filter_name = 'find_edges'
    signal_name = 'pil_find_edges'
    title = 'Find Edges'


class PILSharpen(PILTransformDialog):
    filter_name = 'sharpen'
    signal_name = 'pil_sharpen'
    title = 'Sharpen'


class PILSmooth(PILTransformDialog):
    filter_name = 'smooth'
    signal_name = 'pil_smooth'
    title = 'Smooth'


class PILSmoothMore(PILTransformDialog):
    filter_name = 'smooth_more'
    signal_name = 'pil_smooth_more'
    title = 'Smooth More'
