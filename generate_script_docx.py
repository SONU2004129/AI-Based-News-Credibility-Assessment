import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def generate_script_docx():
    doc = docx.Document()
    
    # Page Margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Styles & Colors
    COLOR_NAVY = RGBColor(15, 34, 64)
    COLOR_TEAL = RGBColor(16, 124, 110)
    COLOR_TEXT = RGBColor(33, 43, 54)

    # Title Header
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("NTCC PRESENTATION SPEAKING SCRIPT\nSlide-by-Slide Spoken Presentation & Viva Defense Guide")
    r_title.bold = True
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = COLOR_NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("Project: AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection\n")
    r_sub.italic = True
    r_sub.font.size = Pt(11)
    r_sub.font.color.rgb = COLOR_TEAL

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_meta = p_meta.add_run("Presenter: Meghnath Marndi (Enrollment No.: A35705223104) | B.Tech CSE (2023–2027)\nFaculty Guide: Dr. Pallab Banerjee (Associate Professor, CSE)\nAmity School of Engineering and Technology, Amity University Jharkhand, Ranchi\nEstimated Total Presentation Time: 13–15 Minutes")
    r_meta.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # Read markdown script
    with open('NTCC_Presentation_Final/NTCC_Presentation_Speaking_Script.md', 'r', encoding='utf-8') as f:
        md_text = f.read()

    slides = md_text.split('### Slide ')
    for slide_raw in slides[1:]:
        lines = slide_raw.strip().split('\n')
        slide_title = "Slide " + lines[0].strip()
        
        # Add Slide Heading
        h = doc.add_heading(level=1)
        r = h.add_run(slide_title)
        r.bold = True
        r.font.size = Pt(14)
        r.font.color.rgb = COLOR_NAVY
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)

        # Parse sections within slide
        content = "\n".join(lines[1:])
        
        # Extract Estimated time
        est_time = ""
        spoken_text = ""
        transition_text = ""

        if "**Estimated speaking time:**" in content:
            parts = content.split("**Estimated speaking time:**")
            subparts = parts[1].split("**What I should say aloud:**")
            est_time = subparts[0].strip()
            if "**Transition to next slide:**" in subparts[1]:
                sub2 = subparts[1].split("**Transition to next slide:**")
                spoken_text = sub2[0].strip()
                transition_text = sub2[1].strip()
            else:
                spoken_text = subparts[1].strip()

        # Add Timing Box
        p_time = doc.add_paragraph()
        r_tlabel = p_time.add_run("Estimated Duration: ")
        r_tlabel.bold = True
        r_tlabel.font.color.rgb = COLOR_TEAL
        p_time.add_run(est_time)
        p_time.paragraph_format.space_after = Pt(4)

        # Add Spoken Text
        p_say_label = doc.add_paragraph()
        r_say = p_say_label.add_run("What You Should Say Aloud:")
        r_say.bold = True
        r_say.font.size = Pt(11)
        r_say.font.color.rgb = COLOR_NAVY
        p_say_label.paragraph_format.space_before = Pt(4)
        p_say_label.paragraph_format.space_after = Pt(2)

        p_speech = doc.add_paragraph()
        p_speech.paragraph_format.left_indent = Inches(0.25)
        p_speech.paragraph_format.right_indent = Inches(0.25)
        # Clean quotes
        clean_speech = spoken_text.replace('> "', '').replace('"', '').replace('> ', '').strip()
        r_speech = p_speech.add_run(clean_speech)
        r_speech.font.size = Pt(10.5)
        r_speech.font.color.rgb = COLOR_TEXT
        p_speech.paragraph_format.space_after = Pt(6)

        # Add Transition if present
        if transition_text:
            p_trans = doc.add_paragraph()
            r_trlabel = p_trans.add_run("Transition to Next Slide: ")
            r_trlabel.bold = True
            r_trlabel.font.color.rgb = COLOR_TEAL
            clean_trans = transition_text.replace('> *"', '').replace('*"', '').replace('> *', '').replace('*', '').strip()
            r_trans = p_trans.add_run(f'"{clean_trans}"')
            r_trans.italic = True
            r_trans.font.size = Pt(10)
            p_trans.paragraph_format.space_after = Pt(12)

    output_docx = "NTCC_Presentation_Final/NTCC_Presentation_Speaking_Script.docx"
    doc.save(output_docx)
    print(f"Successfully generated DOCX speaking script at {output_docx}")

if __name__ == '__main__':
    generate_script_docx()
