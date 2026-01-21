from pptx import Presentation

# python-pptx 내부 상수(PICTURE=13)를 직접 쓰는 대신 안전하게 비교하려면 enum import가 더 좋지만,
# MVP에선 숫자 13로도 동작합니다.
PICTURE_SHAPE_TYPE = 13


def parse_ppt(file_path: str) -> list[dict]:
    prs = Presentation(file_path)
    slides_data: list[dict] = []

    for idx, slide in enumerate(prs.slides):
        title = None
        body: list[str] = []
        image_count = 0

        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                text = shape.text.strip()
                if not text:
                    continue

                # title placeholder가 있으면 제목으로
                if getattr(slide.shapes, "title", None) is not None and shape == slide.shapes.title:
                    title = text
                else:
                    body.append(text)

            elif getattr(shape, "shape_type", None) == PICTURE_SHAPE_TYPE:
                image_count += 1

        slides_data.append(
            {
                "slide_index": idx,
                "title": title,
                "body": body,
                "images": image_count,
            }
        )

    return slides_data
