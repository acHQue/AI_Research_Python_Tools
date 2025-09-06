import fitz  # PyMuPDF
import os
import requests
import json

# ----------------------------
# 1. Extract text & images
# ----------------------------
def scrape_pdf(pdf_path):
    book_name = os.path.splitext(os.path.basename(pdf_path))[0]
    output_text_path = f"{book_name}.txt"
    img_folder = f"{book_name}_img"

    os.makedirs(img_folder, exist_ok=True)

    pdf = fitz.open(pdf_path)
    all_text = []

    for page_num in range(len(pdf)):
        page = pdf[page_num]
        text = page.get_text()
        all_text.append(text)

        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = pdf.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]

            img_filename = os.path.join(img_folder, f"page{page_num+1}_img{img_index+1}.{image_ext}")
            with open(img_filename, "wb") as img_file:
                img_file.write(image_bytes)

    book_content = "\n".join(all_text)

    with open(output_text_path, "w", encoding="utf-8") as text_file:
        text_file.write(book_content)

    print(f"✅ Text saved to: {output_text_path}")
    print(f"✅ Images saved in: {img_folder}")

    return book_name, book_content

# ----------------------------
# 2. Send prompt to Ollama
# ----------------------------
def query_ollama(prompt, model="gpt-oss:20b"):
    url = "http://localhost:11434/api/chat"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }

    response = requests.post(url, json=payload, stream=True)
    if response.status_code == 200:
        output = ""
        for line in response.iter_lines(decode_unicode=True):
            if line:
                try:
                    json_data = json.loads(line)
                    if "message" in json_data and "content" in json_data["message"]:
                        chunk = json_data["message"]["content"]
                        print(chunk, end="")  # live to IDLE
                        output += chunk
                except json.JSONDecodeError:
                    print(f"\nFailed to parse line: {line}")
        print()
        return output
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

# ----------------------------
# 3. Main workflow
# ----------------------------
if __name__ == "__main__":
    pdf_path = "Cyberspace-Escalation-Ladders-or-Lattices_ebook.pdf"

    # Step 1: Extract PDF content & images
    book_name, book_content = scrape_pdf(pdf_path)

    # Step 2: Ask Ollama to generate 10 questions
    question_prompt = (
        f"Based on the following book content, create 10 thoughtful, diverse questions "
        f"that could be used to test understanding of the material:\n\n{book_content}"
    )

    print("\n--- Generating ---\n")
    questions = query_ollama(question_prompt)

    # Step 3: Save Ollama output to a results file
    if questions:
        results_file = f"{book_name}_results.txt"
        with open(results_file, "w", encoding="utf-8") as f:
            f.write(questions)
        print(f"\n✅ Ollama output saved to: {results_file}")
