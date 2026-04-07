from io import BytesIO
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.dml import MSO_FILL
from pptx.util import Pt


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
SOURCE_DECK = RESULTS / "MultiAgent_HandsOn_Training.pptx"
TEMPLATE_DECK = RESULTS / "Poperpoint templete to be used.pptx"
OUTPUT_DECK = RESULTS / "MultiAgent_HandsOn_Training_Reframed.pptx"


def remove_all_slides(prs: Presentation) -> None:
    slide_ids = list(prs.slides._sldIdLst)
    for slide_id in slide_ids:
        rel_id = slide_id.rId
        prs.part.drop_rel(rel_id)
        prs.slides._sldIdLst.remove(slide_id)


def copy_text_frame(src_frame, dst_frame) -> None:
    dst_frame.clear()
    dst_frame.word_wrap = src_frame.word_wrap
    dst_frame.auto_size = src_frame.auto_size

    for p_index, src_paragraph in enumerate(src_frame.paragraphs):
        dst_paragraph = dst_frame.paragraphs[0] if p_index == 0 else dst_frame.add_paragraph()
        dst_paragraph.text = src_paragraph.text
        dst_paragraph.level = src_paragraph.level
        dst_paragraph.alignment = src_paragraph.alignment

        for src_run, dst_run in zip(src_paragraph.runs, dst_paragraph.runs, strict=False):
            dst_run.font.bold = src_run.font.bold
            dst_run.font.italic = src_run.font.italic
            dst_run.font.underline = src_run.font.underline
            dst_run.font.size = src_run.font.size or Pt(18)
            dst_run.font.name = src_run.font.name
            try:
                if src_run.font.color.rgb:
                    dst_run.font.color.rgb = src_run.font.color.rgb
            except Exception:
                pass


def copy_fill(src_fill, dst_fill) -> None:
    try:
        fill_type = src_fill.type
    except Exception:
        return

    if fill_type == MSO_FILL.SOLID:
        dst_fill.solid()
        try:
            if src_fill.fore_color.rgb:
                dst_fill.fore_color.rgb = src_fill.fore_color.rgb
        except Exception:
            pass
        try:
            dst_fill.transparency = src_fill.transparency
        except Exception:
            pass
    else:
        dst_fill.background()


def copy_line(src_line, dst_line) -> None:
    try:
        if src_line.color.rgb:
            dst_line.color.rgb = src_line.color.rgb
    except Exception:
        pass
    try:
        dst_line.width = src_line.width
    except Exception:
        pass
    try:
        dst_line.transparency = src_line.transparency
    except Exception:
        pass


def copy_text_shape(src_shape, dst_slide) -> None:
    if src_shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
        dst_shape = dst_slide.shapes.add_shape(
            src_shape.auto_shape_type,
            src_shape.left,
            src_shape.top,
            src_shape.width,
            src_shape.height,
        )
        copy_fill(src_shape.fill, dst_shape.fill)
        copy_line(src_shape.line, dst_shape.line)
        if src_shape.has_text_frame:
            copy_text_frame(src_shape.text_frame, dst_shape.text_frame)
    else:
        dst_shape = dst_slide.shapes.add_textbox(
            src_shape.left,
            src_shape.top,
            src_shape.width,
            src_shape.height,
        )
        copy_fill(src_shape.fill, dst_shape.fill)
        copy_line(src_shape.line, dst_shape.line)
        if src_shape.has_text_frame:
            copy_text_frame(src_shape.text_frame, dst_shape.text_frame)


def copy_picture_shape(src_shape, dst_slide) -> None:
    image_stream = BytesIO(src_shape.image.blob)
    dst_slide.shapes.add_picture(
        image_stream,
        src_shape.left,
        src_shape.top,
        src_shape.width,
        src_shape.height,
    )


def build_presentation() -> None:
    src_prs = Presentation(str(SOURCE_DECK))
    dst_prs = Presentation(str(TEMPLATE_DECK))
    remove_all_slides(dst_prs)

    for src_slide in src_prs.slides:
        dst_slide = dst_prs.slides.add_slide(dst_prs.slide_layouts[3])
        for src_shape in src_slide.shapes:
            if src_shape.shape_type in {MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.TEXT_BOX}:
                copy_text_shape(src_shape, dst_slide)
            elif src_shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                copy_picture_shape(src_shape, dst_slide)

    dst_prs.save(str(OUTPUT_DECK))


if __name__ == "__main__":
    build_presentation()
