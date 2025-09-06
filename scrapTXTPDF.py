import fitz  # PyMuPDF
import os

def scrape_pdf(pdf_path, output_text_path, img_folder):
    # Create image folder if it doesn't exist
    os.makedirs(img_folder, exist_ok=True)

    # Open the PDF
    pdf = fitz.open(pdf_path)

    all_text = []

    for page_num in range(len(pdf)):
        page = pdf[page_num]

        # --- Extract text ---
        text = page.get_text()
        all_text.append(text)

        # --- Extract images ---
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = pdf.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]

            img_filename = f"{img_folder}/page{page_num+1}_img{img_index+1}.{image_ext}"
            with open(img_filename, "wb") as img_file:
                img_file.write(image_bytes)

    # Save all text to file
    with open(output_text_path, "w", encoding="utf-8") as text_file:
        text_file.write("\n".join(all_text))

    print(f"✅ Text saved to: {output_text_path}")
    print(f"✅ Images saved in: {img_folder}")

if __name__ == "__main__":
    scrape_pdf(
        pdf_path="Cyberspace-Escalation-Ladders-or-Lattices_ebook.pdf",          # Your PDF file
        output_text_path="output.txt",  # Where to save text
        img_folder="img"                # Folder for images
    )
