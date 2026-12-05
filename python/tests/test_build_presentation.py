
"""Test the Markdown-driven presentation generator.

Design Pattern:
    None. These are focused unit tests.

Pattern Rationale:
    Tests verify the parser independently of PowerPoint creation.

Typical Usage:
    Run with pytest from the python directory.
"""

from pathlib import Path
import sys

REPORTS_DIR = Path(__file__).resolve().parents[1] / "reports"
sys.path.insert(0, str(REPORTS_DIR))

from build_presentation import parse_outline


def test_parse_outline_reads_slide_titles_and_bullets(tmp_path):
    """Read multiple slides from a fictional Markdown outline."""
    outline = tmp_path / "outline.md"

    outline.write_text(
        "# Slide 1 — Introduction\n"
        "## The Problem\n"
        "- 38 parking spaces\n"
        "- Manual inspections\n"
        "\n"
        "## Slide 2 — Data Collection\n"
        "- Google Forms\n"
        "- Google Sheets\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)

    assert len(slides) == 2

    assert slides[0]["title"] == "Introduction"
    assert slides[0]["bullets"] == [
        "38 parking spaces",
        "Manual inspections",
    ]

    assert slides[1]["title"] == "Data Collection"
    assert slides[1]["bullets"] == [
        "Google Forms",
        "Google Sheets",
    ]


def test_parse_outline_preserves_chart_reference(tmp_path):
    """Preserve a Markdown chart reference for PowerPoint rendering."""
    outline = tmp_path / "outline.md"

    outline.write_text(
        "## Slide 7 — Model Comparison\n"
        "- Synthetic results only\n"
        "![Synthetic model comparison](model_comparison.png)\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)

    assert len(slides) == 1
    assert slides[0]["images"] == [
        {
            "alt": "Synthetic model comparison",
            "path": "model_comparison.png",
        }
    ]


def test_add_slide_image(tmp_path):
    """Insert a fictional chart image into a PowerPoint slide."""
    from PIL import Image

    from build_presentation import add_slide_image, create_presentation

    image_path = tmp_path / "fictional_chart.png"
    Image.new("RGB", (800, 450), "white").save(image_path)

    presentation = create_presentation()
    slide = presentation.slides.add_slide(
        presentation.slide_layouts[6]
    )

    add_slide_image(slide, image_path)

    assert len(slide.shapes) == 1
    assert slide.shapes[0].shape_type == 13


def test_tall_image_fits_within_slide(tmp_path):
    """Keep a tall image inside the slide's available space."""
    from PIL import Image

    from build_presentation import add_slide_image, create_presentation

    image_path = tmp_path / "tall_chart.png"
    Image.new("RGB", (300, 1200), "white").save(image_path)

    presentation = create_presentation()
    slide = presentation.slides.add_slide(
        presentation.slide_layouts[6]
    )

    add_slide_image(slide, image_path)

    picture = slide.shapes[0]

    assert picture.left >= 0
    assert picture.top >= 0
    assert picture.left + picture.width <= presentation.slide_width
    assert picture.top + picture.height <= presentation.slide_height


def test_build_slides_from_markdown(tmp_path):
    """Generate PowerPoint slides from a fictional Markdown outline."""
    from build_presentation import (
        build_slides,
        create_presentation,
        parse_outline,
    )

    outline = tmp_path / "outline.md"
    outline.write_text(
        "# Slide 1 — Introduction\n"
        "- First observation\n"
        "\n"
        "## Slide 2 — Findings\n"
        "- Second observation\n",
        encoding="utf-8",
    )

    slide_data = parse_outline(outline)
    presentation = create_presentation()

    build_slides(presentation, slide_data)

    assert len(presentation.slides) == 2
    assert "Introduction" in presentation.slides[0].shapes[0].text
    assert "Findings" in presentation.slides[1].shapes[0].text


def test_build_slides_from_markdown(tmp_path):
    """Generate PowerPoint slides from a fictional Markdown outline."""
    from build_presentation import (
        build_slides,
        create_presentation,
        parse_outline,
    )

    outline = tmp_path / "outline.md"
    outline.write_text(
        "# Slide 1 — Introduction\n"
        "- First observation\n"
        "\n"
        "## Slide 2 — Findings\n"
        "- Second observation\n",
        encoding="utf-8",
    )

    slide_data = parse_outline(outline)
    presentation = create_presentation()

    build_slides(presentation, slide_data)

    assert len(presentation.slides) == 2
    assert "Introduction" in presentation.slides[0].shapes[0].text
    assert "Findings" in presentation.slides[1].shapes[0].text


def test_build_slides_inserts_markdown_image(tmp_path):
    """Insert an image referenced by a fictional Markdown slide."""
    from PIL import Image
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    from build_presentation import (
        build_slides,
        create_presentation,
        parse_outline,
    )

    image_path = tmp_path / "chart.png"
    Image.new("RGB", (800, 450), "white").save(image_path)

    outline = tmp_path / "outline.md"
    outline.write_text(
        "## Slide 7 — Model Comparison\n"
        "- Fictional observations only\n"
        "![Comparison chart](chart.png)\n",
        encoding="utf-8",
    )

    presentation = create_presentation()
    slide_data = parse_outline(outline)

    build_slides(presentation, slide_data)

    pictures = [
        shape
        for shape in presentation.slides[0].shapes
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE
    ]

    assert len(pictures) == 1


def test_slide_text_does_not_overlap_chart(tmp_path):
    """Keep slide text and a Markdown chart in separate areas."""
    from PIL import Image
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    from build_presentation import (
        build_slides,
        create_presentation,
        parse_outline,
    )

    Image.new("RGB", (800, 450), "white").save(
        tmp_path / "chart.png"
    )

    outline = tmp_path / "outline.md"
    outline.write_text(
        "## Slide 7 — Model Comparison\n"
        "- Rule flagged 133 fictional observations\n"
        "- Isolation Forest flagged 32\n"
        "![Comparison chart](chart.png)\n",
        encoding="utf-8",
    )

    presentation = create_presentation()
    build_slides(presentation, parse_outline(outline))

    slide = presentation.slides[0]
    pictures = [
        shape for shape in slide.shapes
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE
    ]
    text_boxes = [
        shape for shape in slide.shapes
        if shape.has_text_frame
        and "Rule flagged" in shape.text
    ]

    assert len(pictures) == 1
    assert len(text_boxes) == 1

    picture = pictures[0]
    text_box = text_boxes[0]

    separated_horizontally = (
        text_box.left + text_box.width <= picture.left
        or picture.left + picture.width <= text_box.left
    )
    separated_vertically = (
        text_box.top + text_box.height <= picture.top
        or picture.top + picture.height <= text_box.top
    )

    assert separated_horizontally or separated_vertically


def test_long_slide_limits_visible_bullets():
    """Keep dense outline content from overflowing a slide."""
    from build_presentation import build_slides, create_presentation

    bullets = [f"Fictional research point {i}" for i in range(18)]

    presentation = create_presentation()
    build_slides(
        presentation,
        [{"title": "Conclusions", "bullets": bullets, "images": []}],
    )

    slide = presentation.slides[0]
    body_boxes = [
        shape
        for shape in slide.shapes
        if shape.has_text_frame and "Fictional research point" in shape.text
    ]

    assert len(body_boxes) == 1

    displayed = body_boxes[0].text
    assert displayed.count("Fictional research point") <= 4

    notes = slide.notes_slide.notes_text_frame.text

    assert "Fictional research point 0" in notes
    assert "Fictional research point 17" in notes


def test_parse_outline_selects_presentation_highlights(tmp_path):
    """Select explicit highlights without losing supporting details."""
    from build_presentation import parse_outline

    outline = tmp_path / "outline.md"
    outline.write_text(
        "## Slide 7 — Model Comparison\n"
        "### Presentation Highlights\n"
        "- Rule: 133 flagged\n"
        "- Isolation Forest: 32 flagged\n"
        "- LOF: Not scored\n"
        "- Synthetic data only\n"
        "\n"
        "### Supporting Details\n"
        "- Only 23 distinct feature patterns\n"
        "- Results do not establish real-world accuracy\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)

    assert len(slides) == 1

    assert slides[0]["highlights"] == [
        "Rule: 133 flagged",
        "Isolation Forest: 32 flagged",
        "LOF: Not scored",
        "Synthetic data only",
    ]

    assert len(slides[0]["bullets"]) == 6


def test_build_slides_displays_explicit_highlights():
    """Display selected highlights rather than the first outline bullets."""
    from build_presentation import build_slides, create_presentation

    presentation = create_presentation()

    build_slides(
        presentation,
        [
            {
                "title": "Model Comparison",
                "bullets": [
                    "Background detail one",
                    "Background detail two",
                    "Rule: 133 flagged",
                    "LOF: Not scored",
                ],
                "highlights": [
                    "Rule: 133 flagged",
                    "LOF: Not scored",
                ],
                "images": [],
            }
        ],
    )

    slide = presentation.slides[0]
    visible_text = "\n".join(
        shape.text for shape in slide.shapes if shape.has_text_frame
    )
    notes_text = slide.notes_slide.notes_text_frame.text

    assert "Rule: 133 flagged" in visible_text
    assert "LOF: Not scored" in visible_text
    assert "Background detail one" not in visible_text

    assert "Background detail one" in notes_text
    assert "Background detail two" in notes_text

def test_model_comparison_uses_visual_cards():
    """Model comparison must use reproducible visual cards."""
    from build_presentation import build_slides, create_presentation

    presentation = create_presentation()

    build_slides(
        presentation,
        [{
            "title": "Model Comparison and Findings",
            "bullets": [
                "Two-check rule: 133 flagged vehicle-day rows",
                "Isolation Forest: 32 flagged vehicle-day rows",
                "LOF: Not scored due to duplicate feature patterns",
                "Synthetic data only; flags are not confirmed violations",
            ],
            "highlights": [
                "Two-check rule: 133 flagged vehicle-day rows",
                "Isolation Forest: 32 flagged vehicle-day rows",
                "LOF: Not scored due to duplicate feature patterns",
                "Synthetic data only; flags are not confirmed violations",
            ],
            "images": [],
        }],
    )

    slide = presentation.slides[0]

    visible_text = "\n".join(
        shape.text
        for shape in slide.shapes
        if shape.has_text_frame
    )

    assert "133" in visible_text
    assert "32" in visible_text
    assert "LOF" in visible_text
    assert "Flag counts (not accuracy)" in visible_text
    assert "KEY TAKEAWAY" in visible_text


def test_speaker_notes_have_grouped_cues_and_original_details():
    """Show spaced speaking cues above the full original notes."""
    from build_presentation import build_slides, create_presentation

    presentation = create_presentation()

    build_slides(
        presentation,
        [{
            "title": "Machine Learning",
            "bullets": [
                "Isolation Forest finds unusual combinations.",
                "Contamination controls the anomaly threshold.",
                "LOF compares neighbouring observations.",
                "The original technical explanation is preserved.",
            ],
            "highlights": [
                "ISOLATION FOREST: Finds unusual parking patterns.",
                "CONTAMINATION - 10%: Sets the flagging threshold.",
                "CONTAMINATION - 10%: Not an accuracy measurement.",
                "LOF: Compares nearby parking patterns.",
            ],
            "images": [],
        }],
    )

    slide = presentation.slides[0]
    paragraphs = [
        p.text
        for p in slide.notes_slide.notes_text_frame.paragraphs
    ]

    assert "ISOLATION FOREST" in paragraphs
    assert "- Finds unusual parking patterns." in paragraphs

    assert "CONTAMINATION - 10%" in paragraphs
    assert "- Sets the flagging threshold." in paragraphs
    assert "- Not an accuracy measurement." in paragraphs

    assert "LOF" in paragraphs
    assert "- Compares nearby parking patterns." in paragraphs

    assert "" in paragraphs  # Spacing between sections

    original_text = "\n".join(paragraphs)
    assert "FULL ORIGINAL NOTES" in original_text
    assert "The original technical explanation is preserved." in original_text


def test_speaker_cues_use_headings_and_preserve_original_notes():
    """Use dedicated speaking cues with clear paragraph spacing."""
    from build_presentation import build_slides, create_presentation

    presentation = create_presentation()

    build_slides(
        presentation,
        [{
            "title": "Machine Learning",
            "bullets": [
                "Original explanation about Isolation Forest.",
                "Original explanation about LOF.",
            ],
            "highlights": [
                "Visible presentation point.",
            ],
            "speaker_cues": [
                ("ISOLATION FOREST", [
                    "Finds unusual parking patterns.",
                ]),
                ("CONTAMINATION - 10%", [
                    "Sets the flagging threshold.",
                    "Not an accuracy measurement.",
                ]),
                ("LOF", [
                    "Compares nearby parking patterns.",
                ]),
            ],
            "images": [],
        }],
    )

    notes = [
        paragraph.text
        for paragraph in presentation.slides[
            0
        ].notes_slide.notes_text_frame.paragraphs
    ]

    assert "ISOLATION FOREST" in notes
    assert "- Finds unusual parking patterns." in notes
    assert "CONTAMINATION - 10%" in notes
    assert "- Sets the flagging threshold." in notes
    assert "- Not an accuracy measurement." in notes
    assert "LOF" in notes

    assert notes.index("ISOLATION FOREST") < notes.index(
        "FULL ORIGINAL NOTES"
    )

    assert notes.index("FULL ORIGINAL NOTES") < notes.index(
        "Original explanation about Isolation Forest."
    )

    assert notes.count("") >= 3

    assert "KEY POINT" not in notes


def test_parse_outline_reads_grouped_speaker_cues(tmp_path):
    """Read speaker cue headings and bullets from Markdown."""
    from build_presentation import parse_outline

    outline = tmp_path / "outline.md"
    outline.write_text(
        "## Slide 6 — Machine Learning\n"
        "### Presentation Highlights\n"
        "- Isolation Forest and LOF\n"
        "\n"
        "### Speaker Cues\n"
        "#### ISOLATION FOREST\n"
        "- Finds unusual parking patterns.\n"
        "#### CONTAMINATION - 10%\n"
        "- Sets the flagging threshold.\n"
        "- Not an accuracy measurement.\n"
        "#### LOF\n"
        "- Compares nearby parking patterns.\n"
        "\n"
        "### Supporting Details\n"
        "- Original explanation must be preserved.\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)

    assert slides[0]["speaker_cues"] == [
        ("ISOLATION FOREST", [
            "Finds unusual parking patterns.",
        ]),
        ("CONTAMINATION - 10%", [
            "Sets the flagging threshold.",
            "Not an accuracy measurement.",
        ]),
        ("LOF", [
            "Compares nearby parking patterns.",
        ]),
    ]

    assert "Original explanation must be preserved." in (
        slides[0]["bullets"]
    )


def test_parse_outline_resets_section_between_slides(tmp_path):
    """Speaker cue sections must not carry over to another slide."""
    from build_presentation import parse_outline

    outline = tmp_path / "outline.md"
    outline.write_text(
        "## Slide 1 — First Slide\n"
        "### Speaker Cues\n"
        "#### FIRST CLUE\n"
        "- Remember the parking mystery.\n"
        "\n"
        "## Slide 2 — Second Slide\n"
        "- A normal bullet on the next slide.\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)

    assert len(slides) == 2
    assert slides[0]["speaker_cues"] == [
        ("FIRST CLUE", ["Remember the parking mystery."])
    ]
    assert slides[1]["speaker_cues"] == []
    assert slides[1]["bullets"] == [
        "A normal bullet on the next slide."
    ]


def test_real_outline_builds_ten_slides_with_new_detective_chapters():
    """Verify the approved ten-slide outline and its key results."""
    from build_presentation import build_slides, create_presentation

    outline_path = REPORTS_DIR / "PRESENTATION_OUTLINE.md"
    slides = parse_outline(outline_path)

    assert len(slides) == 10

    assert slides[7]["title"] == (
        "Detective Neighbour's Unfinished Case: LOF"
    )
    assert slides[8]["title"] == (
        "Detective Forest's Unexpected Discovery"
    )
    assert slides[9]["title"] == (
        "Conclusions, Limitations and Future Work"
    )

    presentation = create_presentation()
    build_slides(presentation, slides)

    assert len(presentation.slides) == 10

    for index in (7, 8):
        slide = presentation.slides[index]

        visible_text = "\n".join(
            shape.text
            for shape in slide.shapes
            if shape.has_text_frame
        )

        notes = slide.notes_slide.notes_text_frame.text

        assert "FULL ORIGINAL NOTES" in notes
        assert "KEY POINT" not in notes
        assert "####" not in notes
        assert visible_text.strip()

    lof_text = "\n".join(
        shape.text
        for shape in presentation.slides[7].shapes
        if shape.has_text_frame
    )
    assert "91" in lof_text
    assert "108" in lof_text

    forest_text = "\n".join(
        shape.text
        for shape in presentation.slides[8].shapes
        if shape.has_text_frame
    )
    assert "42.5%" in forest_text
    assert "29.9%" in forest_text


def test_quick_speaking_cues_appear_before_original_notes():
    """Place three compact story cues first without losing detailed notes."""
    from build_presentation import build_slides, create_presentation

    presentation = create_presentation()

    build_slides(
        presentation,
        [{
            "title": "Conclusions, Limitations and Future Work",
            "highlights": ["Human verification is required."],
            "quick_cues": [
                ("THE DETECTIVES RETURN",
                 "They found clues, not proven violations."),
                ("REMEMBER CAR B?",
                 "Maybe it's a patient. A human must investigate."),
                ("OUR FINAL LESSON",
                 "Protect parking without blaming innocent visitors."),
            ],
            "speaker_cues": [
                ("BACK AT OUR BUSY CLINIC", [
                    "Our detectives have finished their investigation.",
                ]),
            ],
            "bullets": [
                "Original detailed technical explanation must survive.",
            ],
            "images": [],
        }],
    )

    paragraphs = [
        p.text
        for p in presentation.slides[0]
        .notes_slide.notes_text_frame.paragraphs
    ]

    text = "\n".join(paragraphs)

    assert "QUICK SPEAKING CUES" in paragraphs

    for heading in (
        "THE DETECTIVES RETURN",
        "REMEMBER CAR B?",
        "OUR FINAL LESSON",
    ):
        assert heading in paragraphs

    assert paragraphs.index("QUICK SPEAKING CUES") < (
        paragraphs.index("BACK AT OUR BUSY CLINIC")
    )

    assert "BACK AT OUR BUSY CLINIC" in text
    assert "FULL ORIGINAL NOTES" in text
    assert "Original detailed technical explanation must survive." in text


def test_parse_outline_reads_quick_speaking_cues(tmp_path):
    """Read compact speaking cues without losing detailed story notes."""
    from build_presentation import parse_outline

    outline = tmp_path / "outline.md"
    outline.write_text(
        "## Slide 9 — Detective Forest\n"
        "### Quick Speaking Cues\n"
        "#### THE SURPRISE\n"
        "- Complaint days had more anomaly flags.\n"
        "#### THE EXPERIMENT\n"
        "- Compare six features with three.\n"
        "### Speaker Cues\n"
        "#### THE FULL STORY\n"
        "- Our detective investigated the clues.\n"
        "### Technical Details\n"
        "- Original technical findings are preserved.\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)
    slide = slides[0]

    assert slide["quick_cues"] == [
        (
            "THE SURPRISE",
            ["Complaint days had more anomaly flags."],
        ),
        (
            "THE EXPERIMENT",
            ["Compare six features with three."],
        ),
    ]

    assert slide["speaker_cues"] == [
        ("THE FULL STORY", [
            "Our detective investigated the clues.",
        ]),
    ]

    assert "Original technical findings are preserved." in (
        slide["bullets"]
    )

    assert "Complaint days had more anomaly flags." not in (
        slide["bullets"]
    )


def test_quick_speaking_cue_accepts_two_reminders(tmp_path):
    """Allow up to two reminders per quick speaking cue."""
    from build_presentation import parse_outline

    outline = tmp_path / "two_reminders.md"
    outline.write_text(
        "## Slide 1 — Detective Story\n"
        "### Quick Speaking Cues\n"
        "#### THE CHIEF INVESTIGATES\n"
        "- The detective finds unusual clues.\n"
        "- The chief asks what caused them.\n"
        "#### THE NEXT CHAPTER\n"
        "- Time to investigate further.\n",
        encoding="utf-8",
    )

    slides = parse_outline(outline)

    assert slides[0]["quick_cues"] == [
        (
            "THE CHIEF INVESTIGATES",
            [
                "The detective finds unusual clues.",
                "The chief asks what caused them.",
            ],
        ),
        (
            "THE NEXT CHAPTER",
            ["Time to investigate further."],
        ),
    ]


def test_quick_speaking_cue_rejects_three_reminders(tmp_path):
    """Reject more than two reminders beneath a quick cue."""
    import pytest
    from build_presentation import parse_outline

    outline = tmp_path / "three_reminders.md"
    outline.write_text(
        "## Slide 1 — Detective Story\n"
        "### Quick Speaking Cues\n"
        "#### THE CHIEF INVESTIGATES\n"
        "- First reminder.\n"
        "- Second reminder.\n"
        "- Third reminder.\n",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="maximum of two reminders",
    ):
        parse_outline(outline)


def test_powerpoint_displays_two_quick_reminders():
    """Display both quick reminders and preserve original story notes."""
    from build_presentation import build_slides, create_presentation

    presentation = create_presentation()

    build_slides(presentation, [{
        "title": "Detective Story",
        "highlights": ["The investigation continues."],
        "quick_cues": [
            ("THE CHIEF INVESTIGATES", [
                "The detective finds unusual clues.",
                "The chief asks what caused them.",
            ]),
        ],
        "speaker_cues": [
            ("THE FULL STORY", [
                "The detectives investigate the mystery.",
            ]),
        ],
        "bullets": [
            "Original technical explanation must survive.",
        ],
        "images": [],
    }])

    notes = [
        p.text
        for p in presentation.slides[0]
        .notes_slide.notes_text_frame.paragraphs
    ]

    first = notes.index("- The detective finds unusual clues.")
    second = notes.index("- The chief asks what caused them.")
    detailed = notes.index("DETAILED STORY NOTES")
    original = notes.index("FULL ORIGINAL NOTES")

    assert first < second < detailed < original
    assert "THE FULL STORY" in notes
    assert "Original technical explanation must survive." in notes
